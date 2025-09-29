import os
import time
import asyncio
import discord
from typing import Optional 

from .cards import Deck, Renderer, Card
from .ai import AIAgent
from .daifugo import DaifugoRuleset

class MatchEngine:
    def __init__(self, channel: discord.TextChannel, players: list[discord.Member], ruleset: DaifugoRuleset, db, ai: Optional[str]=None):
        self.channel = channel
        self.players = players[:2] if len(players) >= 2 and ai is None else players[:1]
        self.ruleset = ruleset
        self.db = db
        self.ai_name = ai  # None for PvP

        self.renderer = Renderer(os.getenv('CARD_ASSETS_DIR','./assets/cards'))
        self.hands: dict[int, list[Card]] = {}
        self.turn_idx = 0
        self.top_strength: int | None = None
        self.started_at = 0.0
        self.ended_at = 0.0
        self.ai_agent = AIAgent(ai) if ai else None

    async def setup(self):
        # ensure both players have profiles
        for m in self.players:
            await self.db.ensure_user(m.id)
        if self.ai_agent:
            # single human vs AI; create a visible AI pseudo-user mention text
            pass

    async def deal(self):
        deck = Deck()
        n = 2 if self.ai_agent else len(self.players)
        chunks = deck.deal(n)
        if self.ai_agent:
            self.hands[self.players[0].id] = chunks[0]
            self.hands[0] = chunks[1]  # AI key = 0
        else:
            for i, m in enumerate(self.players):
                self.hands[m.id] = chunks[i]
        self.started_at = time.time()
        self.turn_idx = 0
        self.top_strength = None

    def _order(self):
        return ([self.players[0].id, 0] if self.ai_agent else [m.id for m in self.players])

    async def show_hands(self):
        # PRIVATE: send each player their hand as list with indices
        for pid, hand in self.hands.items():
            if pid == 0:  # AI skip
                continue
            member = self.channel.guild.get_member(pid)
            if member:
                listing = '\n'.join([f'{i+1:>2}: {c.key}' for i, c in enumerate(sorted(hand, key=lambda c: c.strength()))])
                try:
                    await member.send(f'Your hand for match in {self.channel.mention}:\n```\n{listing}\n```')
                except discord.Forbidden:
                    await self.channel.send(f"{member.mention} Enable DMs to receive your hand list.")

    async def sort_hand(self, user: discord.Member):
        hand = self.hands.get(user.id)
        if hand:
            hand.sort(key=lambda c: c.strength())

    async def play_card(self, user: discord.Member, index: int):
        order = self._order()
        current = order[self.turn_idx % len(order)]
        uid = user.id
        if current != uid:
            return False, 'Not your turn.'
        hand = self.hands.get(uid)
        if not hand:
            return False, 'You have no cards?'
        if index < 1 or index > len(hand):
            return False, 'Invalid index.'
        # convert to current sorted ordering
        hand.sort(key=lambda c: c.strength())
        card = hand[index-1]
        if self.top_strength is not None and card.strength() <= self.top_strength:
            return False, f'You must beat {self.top_strength}.'
        # play
        hand.pop(index-1)
        self.top_strength = card.strength()
        await self.channel.send(f'{user.mention} plays **{card.key}**')
        # win check
        if not hand:
            await self.finish(winner_id=uid)
            return True, 'You win!'
        # next turn (maybe AI)
        self.turn_idx += 1
        if self.ai_agent and order[self.turn_idx % len(order)] == 0:
            await asyncio.sleep(1.0)
            await self._ai_turn()
        return True, 'Played.'

    async def _ai_turn(self):
        hand = self.hands[0]
        hand.sort(key=lambda c: c.strength())
        idx = self.ai_agent.choose_index(hand, self.top_strength)
        if idx is None:
            await self.channel.send('**AI passes.**')
            self.top_strength = None
            self.turn_idx += 1
            return
        card = hand.pop(idx)
        self.top_strength = card.strength()
        await self.channel.send(f'**AI** plays **{card.key}**')
        if not hand:
            await self.finish(winner_id=0)
            return
        self.turn_idx += 1

    async def pass_turn(self, user: discord.Member):
        order = self._order()
        current = order[self.turn_idx % len(order)]
        if current != user.id:
            return False, 'Not your turn.'
        self.top_strength = None
        self.turn_idx += 1
        await self.channel.send(f'{user.mention} **passes**')
        if self.ai_agent and order[self.turn_idx % len(order)] == 0:
            await asyncio.sleep(1.0)
            await self._ai_turn()
        return True, 'Passed.'

    async def finish(self, winner_id: int):
        self.ended_at = time.time()
        dur = self.ended_at - self.started_at
        # ELO magnitude by duration
        if dur <= 30:
            delta = 500
        elif dur < 5*60:
            delta = 200
        elif dur < 30*60:
            delta = 100
        else:
            delta = 50

        if self.ai_agent:
            human = self.players[0]
            if winner_id == 0:
                await self.db.update_elo(human.id, -delta)
                await self.channel.send(f'**AI wins.** {human.mention} ELO −{delta}')
            else:
                await self.db.update_elo(human.id, +delta)
                await self.channel.send(f'{human.mention} **wins!** ELO +{delta}')
                # legend win counter for Ghost unlock
                if self.ai_name == 'legend':
                    await self.db.add_legend_win(human.id)
        else:
            # PvP: first listed player id check
            pids = [m.id for m in self.players]
            loser_id = pids[0] if winner_id == pids[1] else pids[1]
            await self.db.update_elo(winner_id, +delta)
            await self.db.update_elo(loser_id, -delta)
            w = self.channel.guild.get_member(winner_id)
            l = self.channel.guild.get_member(loser_id)
            await self.channel.send(f'Winner: {w.mention} (+{delta})  |  Loser: {l.mention} (−{delta})')