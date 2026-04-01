import tkinter as tk
from tkinter import font, messagebox

class DragonGateProFinal:
    def __init__(self, root):
        self.root = root
        self.root.title("🧧 射龍門專業分析儀 - 實戰強化版 🧧")
        self.root.resizable(False, False)
        self.root.configure(bg="#B71C1C")

        self.suits = ['♠', '♥', '♦', '♣']
        self.ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        self.rank_map = {r: i+1 for i, r in enumerate(self.ranks)}
        
        self.reset_data()
        self.setup_fonts()
        self.setup_ui()
        self.update_analysis()

    def reset_data(self):
        self.deck = {f"{s}{r}": True for s in self.suits for r in self.ranks}
        self.current_posts = []
        self.current_draw = None

    def setup_fonts(self):
        self.title_f = font.Font(family="Microsoft JhengHei", size=24, weight="bold")
        # 取消陰影後，使用更粗的黑體字
        self.stat_f = font.Font(family="Microsoft JhengHei", size=20, weight="bold")
        self.tips_f = font.Font(family="Microsoft JhengHei", size=18, weight="bold")
        self.btn_f = font.Font(family="Arial", size=11, weight="bold")

    def setup_ui(self):
        # --- 標題區 ---
        title_frame = tk.Frame(self.root, bg="#B71C1C", pady=15)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="🧧 射龍門 · 實戰數據中心 🧧", font=self.title_f, 
                 fg="#FFD700", bg="#B71C1C").pack()

        # --- 牌陣區 (4列 x 13行) ---
        self.card_frame = tk.Frame(self.root, bg="#B71C1C", padx=15, pady=5)
        self.card_frame.pack()
        
        self.buttons = {}
        for row_idx, s in enumerate(self.suits):
            for col_idx, r in enumerate(self.ranks):
                card_id = f"{s}{r}"
                fg_color = "#D32F2F" if s in ['♥', '♦'] else "#212121"
                btn = tk.Button(self.card_frame, text=card_id, width=5, height=2,
                                font=self.btn_f, fg=fg_color, bg="#FFF9C4",
                                relief="raised", bd=2,
                                command=lambda c=card_id: self.on_card_click(c))
                btn.grid(row=row_idx, column=col_idx, padx=2, pady=2)
                self.buttons[card_id] = btn

        # --- 數據分析區 (純黑字體，無陰影) ---
        self.info_container = tk.Frame(self.root, bg="#FFD700", bd=6, relief="ridge")
        self.info_container.pack(fill="both", padx=30, pady=10)
        
        # 使用 Label 直接顯示文字，解析度最高
        self.prob_display = tk.Label(self.info_container, text="", font=self.stat_f, 
                                    fg="#000000", bg="#FFD700", justify="left", 
                                    anchor="nw", padx=15, pady=15)
        self.prob_display.pack(fill="both")

        # --- 投注建議區 ---
        self.advice_label = tk.Label(self.root, text="財神正在觀察牌局...", font=self.tips_f, 
                                    fg="#FFD700", bg="#B71C1C", pady=10)
        self.advice_label.pack()

        # --- 控制鈕 ---
        btn_frame = tk.Frame(self.root, bg="#B71C1C", pady=15)
        btn_frame.pack()
        
        tk.Button(btn_frame, text="🧨 下一回合", command=self.confirm_next_round, 
                  bg="#FFD700", fg="#B71C1C", font=("Microsoft JhengHei", 14, "bold"), 
                  width=15, bd=5).pack(side=tk.LEFT, padx=15)
        
        tk.Button(btn_frame, text="🔄 重製", command=self.reset_ui, 
                  bg="#424242", fg="white", font=("Microsoft JhengHei", 14, "bold"), 
                  width=8, bd=5).pack(side=tk.LEFT, padx=15)

    def on_card_click(self, card_id):
        if not self.deck[card_id]: return
        
        # 1. 如果已在柱子中，取消選擇
        if card_id in self.current_posts:
            self.current_posts.remove(card_id)
            self.buttons[card_id].config(bg="#FFF9C4")
        # 2. 如果是抽出的牌，取消選擇
        elif card_id == self.current_draw:
            self.current_draw = None
            self.buttons[card_id].config(bg="#FFF9C4")
        # 3. 選柱子 (最多兩張)
        elif len(self.current_posts) < 2:
            self.current_posts.append(card_id)
            self.buttons[card_id].config(bg="#FFD700")
        # 4. 選抽出的牌 (最多一張)
        elif self.current_draw is None:
            self.current_draw = card_id
            self.buttons[card_id].config(bg="#76FF03")
        
        self.update_analysis()

    def update_analysis(self):
        # 排除已移除和目前場上的牌
        active_deck = [c for c, active in self.deck.items() if active 
                       and c not in self.current_posts and c != self.current_draw]
        total = len(active_deck)

        if len(self.current_posts) < 2:
            msg = f"剩餘牌數: {total}\n請設定兩張【柱子】以計算機率。"
            self.advice_label.config(text="財神正在觀察牌局...", fg="#FFD700")
        else:
            v1 = self.rank_map[self.current_posts[0][1:]]
            v2 = self.rank_map[self.current_posts[1][1:]]
            
            if v1 == v2:
                bigger = sum(1 for c in active_deck if self.rank_map[c[1:]] > v1)
                smaller = sum(1 for c in active_deck if self.rank_map[c[1:]] < v1)
                hit = sum(1 for c in active_deck if self.rank_map[c[1:]] == v1)
                msg = (f"【比大小模式】目標點數: {v1}\n"
                       f"● 大於機率: {self.p(bigger,total)}% ({bigger}張)\n"
                       f"● 小於機率: {self.p(smaller,total)}% ({smaller}張)\n"
                       f"● 再次撞柱: {self.p(hit,total)}% ({hit}張)")
                self.get_advice(max(bigger, smaller)/total, hit/total)
            else:
                low, high = min(v1, v2), max(v1, v2)
                win = sum(1 for c in active_deck if low < self.rank_map[c[1:]] < high)
                hit = sum(1 for c in active_deck if self.rank_map[c[1:]] == low or self.rank_map[c[1:]] == high)
                out = total - win - hit
                msg = (f"【射龍門模式】範圍: {low} ~ {high}\n"
                       f"● 進球勝率: {self.p(win,total)}% ({win}張)\n"
                       f"● 撞柱雙倍: {self.p(hit,total)}% ({hit}張)\n"
                       f"● 越界機率: {self.p(out,total)}% ({out}張)\n"
                       f"● 剩餘計算: {total}張")
                self.get_advice(win/total, hit/total)

        self.prob_display.config(text=msg)

    def p(self, n, d): return f"{(n/d)*100:.1f}" if d > 0 else "0.0"

    def get_advice(self, win_p, hit_p):
        ev = win_p - (hit_p * 2) 
        if hit_p > 0.15: 
            self.advice_label.config(text="🔴 撞柱風險極高，建議棄賽！", fg="#FF5252")
        elif ev > 0.4:
            self.advice_label.config(text="🟢 期望值極高，建議加大注！", fg="#76FF03")
        elif ev > 0.1:
            self.advice_label.config(text="🟡 勝算尚可，建議小注試水。", fg="#FFFF00")
        else:
            self.advice_label.config(text="⚪ 賠率不佳，謹慎觀望。", fg="#EEEEEE")

    def confirm_next_round(self):
        # --- 強制選牌檢查 ---
        if len(self.current_posts) < 2 or self.current_draw is None:
            messagebox.showwarning("選牌未完成", "請務必選滿 3 張牌：\n1. 兩張黃色牌 (柱子)\n2. 一張綠色牌 (抽出的牌)")
            return

        targets = self.current_posts + [self.current_draw]
        for c in targets:
            self.deck[c] = False
            self.buttons[c].config(bg="#333333", fg="#777777", state=tk.DISABLED)
        
        self.current_posts, self.current_draw = [], None
        self.update_analysis()

    def reset_ui(self):
        self.reset_data()
        for c_id, btn in self.buttons.items():
            fg_color = "#D32F2F" if c_id[0] in ['♥', '♦'] else "#212121"
            btn.config(state=tk.NORMAL, bg="#FFF9C4", fg=fg_color)
        self.update_analysis()

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("920x720")
    app = DragonGateProFinal(root)
    root.mainloop()