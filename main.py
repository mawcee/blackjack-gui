import random
import tkinter as tk
from tkinter import messagebox


SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]


class BlackjackGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Neon Blackjack")
        self.root.geometry("980x650")
        self.root.minsize(900, 600)
        self.root.configure(bg="#090C10")

        self.bankroll = 1000.0
        self.current_bet = 50
        self.deck = []
        self.player_hand = []
        self.dealer_hand = []
        self.round_over = False
        self.player_standing = False

        self._build_ui()
        self._new_round()

    @staticmethod
    def _hand_value(hand):
        value = 0
        aces = 0
        for rank, _ in hand:
            if rank in ["J", "Q", "K"]:
                value += 10
            elif rank == "A":
                value += 11
                aces += 1
            else:
                value += int(rank)

        while value > 21 and aces > 0:
            value -= 10
            aces -= 1
        return value

    @staticmethod
    def _is_blackjack(hand):
        return len(hand) == 2 and BlackjackGame._hand_value(hand) == 21

    @staticmethod
    def _money(amount):
        return f"${amount:,.2f}"

    def _build_ui(self) -> None:
        title = tk.Label(
            self.root,
            text="NEON BLACKJACK",
            bg="#090C10",
            fg="#00F5D4",
            font=("Helvetica", 30, "bold"),
            pady=10,
        )
        title.pack()

        self.status_var = tk.StringVar(value="Welcome to Neon Blackjack")
        status = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg="#090C10",
            fg="#F8F9FA",
            font=("Helvetica", 14),
        )
        status.pack(pady=(0, 8))

        top_bar = tk.Frame(self.root, bg="#090C10")
        top_bar.pack(fill="x", padx=20, pady=(0, 8))

        self.bankroll_var = tk.StringVar()
        self.bet_var = tk.StringVar(value=str(self.current_bet))

        tk.Label(
            top_bar,
            textvariable=self.bankroll_var,
            bg="#090C10",
            fg="#FFD166",
            font=("Helvetica", 13, "bold"),
        ).pack(side="left")

        tk.Label(
            top_bar,
            text="Bet:",
            bg="#090C10",
            fg="#F8F9FA",
            font=("Helvetica", 12),
        ).pack(side="right", padx=(0, 8))

        self.bet_entry = tk.Entry(
            top_bar,
            textvariable=self.bet_var,
            width=8,
            justify="center",
            font=("Helvetica", 12, "bold"),
            bg="#1A1F2B",
            fg="#F8F9FA",
            insertbackground="#F8F9FA",
            relief="flat",
        )
        self.bet_entry.pack(side="right")

        self.table_frame = tk.Frame(
            self.root,
            bg="#101722",
            highlightthickness=2,
            highlightbackground="#00BBF9",
            bd=0,
        )
        self.table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.dealer_header_var = tk.StringVar()
        self.player_header_var = tk.StringVar()

        self.dealer_header = tk.Label(
            self.table_frame,
            textvariable=self.dealer_header_var,
            bg="#101722",
            fg="#EF476F",
            font=("Helvetica", 16, "bold"),
            pady=8,
        )
        self.dealer_header.pack(anchor="w", padx=18, pady=(10, 0))

        self.dealer_cards_frame = tk.Frame(self.table_frame, bg="#101722")
        self.dealer_cards_frame.pack(anchor="w", padx=18, pady=(6, 16))

        divider = tk.Frame(self.table_frame, bg="#00BBF9", height=2)
        divider.pack(fill="x", padx=14, pady=4)

        self.player_header = tk.Label(
            self.table_frame,
            textvariable=self.player_header_var,
            bg="#101722",
            fg="#06D6A0",
            font=("Helvetica", 16, "bold"),
            pady=8,
        )
        self.player_header.pack(anchor="w", padx=18, pady=(10, 0))

        self.player_cards_frame = tk.Frame(self.table_frame, bg="#101722")
        self.player_cards_frame.pack(anchor="w", padx=18, pady=(6, 16))

        controls = tk.Frame(self.root, bg="#090C10")
        controls.pack(pady=(0, 18))

        self.hit_btn = self._make_button(controls, "Hit", self.hit, "#06D6A0")
        self.hit_btn.pack(side="left", padx=8)

        self.stand_btn = self._make_button(controls, "Stand", self.stand, "#FFD166")
        self.stand_btn.pack(side="left", padx=8)

        self.new_round_btn = self._make_button(
            controls, "New Round", self._new_round, "#00BBF9"
        )
        self.new_round_btn.pack(side="left", padx=8)

        self.quit_btn = self._make_button(controls, "Quit", self.root.destroy, "#EF476F")
        self.quit_btn.pack(side="left", padx=8)

    def _make_button(self, parent, text, command, color):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="#0B1020",
            activebackground=color,
            activeforeground="#0B1020",
            relief="flat",
            padx=18,
            pady=10,
            font=("Helvetica", 12, "bold"),
            cursor="hand2",
        )

    def _build_deck(self):
        self.deck = [(rank, suit) for suit in SUITS for rank in RANKS]
        random.shuffle(self.deck)

    def _draw(self):
        if not self.deck:
            self._build_deck()
        return self.deck.pop()

    def _render_cards(self, frame, hand, hide_first=False):
        for widget in frame.winfo_children():
            widget.destroy()

        for idx, (rank, suit) in enumerate(hand):
            is_hidden = hide_first and idx == 0
            label = "🂠" if is_hidden else f"{rank}{suit}"
            fg = "#F8F9FA" if not is_hidden else "#AAB1C5"
            if not is_hidden and suit in ["♥", "♦"]:
                fg = "#FF5D8F"

            card = tk.Label(
                frame,
                text=label,
                width=5,
                height=2,
                bg="#1A1F2B",
                fg=fg,
                font=("Helvetica", 22, "bold"),
                relief="ridge",
                bd=2,
                padx=8,
                pady=4,
            )
            card.pack(side="left", padx=6)

    def _update_headers(self, reveal_dealer=False):
        player_val = self._hand_value(self.player_hand)
        self.player_header_var.set(f"Player  |  Value: {player_val}")

        if reveal_dealer:
            dealer_val = self._hand_value(self.dealer_hand)
            self.dealer_header_var.set(f"Dealer  |  Value: {dealer_val}")
        else:
            visible = self.dealer_hand[1:]
            visible_val = self._hand_value(visible)
            self.dealer_header_var.set(f"Dealer  |  Showing: {visible_val}")

    def _refresh_ui(self, reveal_dealer=False):
        self._render_cards(self.player_cards_frame, self.player_hand)
        self._render_cards(
            self.dealer_cards_frame,
            self.dealer_hand,
            hide_first=(not reveal_dealer and not self.round_over),
        )
        self._update_headers(reveal_dealer=reveal_dealer or self.round_over)
        self.bankroll_var.set(f"Bankroll: {self._money(self.bankroll)}")

    def _set_controls(self, in_round: bool):
        hit_state = "normal" if in_round else "disabled"
        self.hit_btn.configure(state=hit_state)
        self.stand_btn.configure(state=hit_state)
        self.new_round_btn.configure(state="disabled" if in_round else "normal")
        self.bet_entry.configure(state="disabled" if in_round else "normal")

    def _resolve_round(self):
        self.round_over = True
        player_val = self._hand_value(self.player_hand)
        dealer_val = self._hand_value(self.dealer_hand)

        if player_val > 21:
            self.status_var.set("Bust! Dealer wins.")
            self.bankroll -= self.current_bet
        elif dealer_val > 21:
            self.status_var.set("Dealer busts! You win.")
            self.bankroll += self.current_bet
        elif player_val > dealer_val:
            self.status_var.set("You win this round.")
            self.bankroll += self.current_bet
        elif player_val < dealer_val:
            self.status_var.set("Dealer wins this round.")
            self.bankroll -= self.current_bet
        else:
            self.status_var.set("Push. It's a tie.")

        self._refresh_ui(reveal_dealer=True)
        self._set_controls(in_round=False)

        if self.bankroll <= 0:
            messagebox.showinfo("Game Over", "Your bankroll is empty. Resetting to $1000.")
            self.bankroll = 1000
            self.bankroll_var.set(f"Bankroll: {self._money(self.bankroll)}")

    def _new_round(self):
        if self.bankroll <= 0:
            self.bankroll = 1000

        try:
            bet = int(self.bet_var.get())
            if bet <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Bet", "Enter a positive whole number for bet.")
            self.bet_var.set(str(self.current_bet))
            return

        if bet > self.bankroll:
            messagebox.showerror("Invalid Bet", "Bet cannot exceed your current bankroll.")
            self.bet_var.set(str(self.current_bet))
            return

        self.current_bet = bet
        self.round_over = False
        self.player_standing = False

        self._build_deck()
        self.player_hand = [self._draw(), self._draw()]
        self.dealer_hand = [self._draw(), self._draw()]

        player_blackjack = self._is_blackjack(self.player_hand)
        dealer_blackjack = self._is_blackjack(self.dealer_hand)

        self.status_var.set("Round started. Hit or stand?")
        self._refresh_ui(reveal_dealer=False)
        self._set_controls(in_round=True)

        if player_blackjack or dealer_blackjack:
            self.round_over = True
            if player_blackjack and dealer_blackjack:
                self.status_var.set("Both have blackjack. Push.")
            elif player_blackjack:
                blackjack_payout = self.current_bet * 1.5
                self.bankroll += blackjack_payout
                self.status_var.set(
                    f"Blackjack! You win 3:2 ({self._money(blackjack_payout)})."
                )
            else:
                self.bankroll -= self.current_bet
                self.status_var.set("Dealer has blackjack. You lose this round.")

            self._refresh_ui(reveal_dealer=True)
            self._set_controls(in_round=False)

    def hit(self):
        if self.round_over:
            return
        self.player_hand.append(self._draw())
        self._refresh_ui(reveal_dealer=False)

        if self._hand_value(self.player_hand) > 21:
            self._resolve_round()

    def stand(self):
        if self.round_over:
            return
        self.player_standing = True
        while self._hand_value(self.dealer_hand) < 17:
            self.dealer_hand.append(self._draw())
        self._resolve_round()


def main():
    root = tk.Tk()
    BlackjackGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
