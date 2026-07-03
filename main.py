import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import hashlib

# -------------------------------
# 保存ファイル
# -------------------------------
TASK_FILE = "tasks.json"
USER_FILE = "users.json"

# -------------------------------
# カラーテーマ（Tierごとの配色）
# -------------------------------
TIER_COLORS = {
    "S": {"bg": "#FFCDD2", "fg": "#B71C1C"},
    "A": {"bg": "#FFE0B2", "fg": "#E65100"},
    "B": {"bg": "#F0F4C3", "fg": "#33691E"},
    "C": {"bg": "#E1F5FE", "fg": "#01579B"},
    "DONE": {"bg": "#E0E0E0", "fg": "#9E9E9E"}
}

# -------------------------------
# タスククラス
# -------------------------------
class Task:
    def __init__(self, title, tier, completed=False):
        self.title = title
        self.tier = tier
        self.completed = completed

    def to_dict(self):
        return {"title": self.title, "tier": self.tier, "completed": self.completed}

# -------------------------------
# タスク管理クラス
# -------------------------------
class TaskManager:
    def __init__(self):
        self.tasks = []
        self.load()

    def add_task(self, title, tier):
        self.tasks.append(Task(title, tier))
        self.save()

    def delete_tasks(self, task_objects):
        for t in task_objects:
            if t in self.tasks: self.tasks.remove(t)
        self.save()

    def toggle_complete_tasks(self, task_objects):
        for t in task_objects:
            if t in self.tasks: t.completed = not t.completed
        self.save()

    def edit_task(self, task_obj, title, tier):
        if task_obj in self.tasks:
            task_obj.title = title
            task_obj.tier = tier
            self.save()

    def delete_completed(self):
        self.tasks = [t for t in self.tasks if not t.completed]
        self.save()

    def get_filtered_and_sorted_tasks(self, tier, sort_mode):
        tier_tasks = [t for t in self.tasks if t.tier == tier]
        if sort_mode == "状態順": return sorted(tier_tasks, key=lambda t: t.completed)
        elif sort_mode == "追加順（逆）": return list(reversed(tier_tasks))
        return tier_tasks

    def get_progress_data(self):
        if not self.tasks: return 0, 0
        completed_count = sum(1 for t in self.tasks if t.completed)
        return int((completed_count / len(self.tasks)) * 100), f"{completed_count} / {len(self.tasks)} 完了"

    def save(self):
        with open(TASK_FILE, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tasks], f, ensure_ascii=False, indent=4)

    def load(self):
        if not os.path.exists(TASK_FILE): return
        try:
            with open(TASK_FILE, "r", encoding="utf-8") as f:
                self.tasks = [Task(i["title"], i["tier"], i["completed"]) for i in json.load(f)]
        except Exception: self.tasks = []

# -------------------------------
# 認証システム
# -------------------------------
class AuthService:
    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    @staticmethod
    def load_users():
        if not os.path.exists(USER_FILE): return {}
        try:
            with open(USER_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except Exception: return {}

    @classmethod
    def register_user(cls, email, password):
        users = cls.load_users()
        if email in users: return False, "このメールアドレスは既に登録されています。"
        users[email] = cls._hash_password(password)
        with open(USER_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=4)
        return True, "ユーザー登録が完了しました！"

    @classmethod
    def login_user(cls, email, password):
        users = cls.load_users()
        if email not in users: return False
        return users[email] == cls._hash_password(password)

# -------------------------------
# ログイン画面
# -------------------------------
class LoginWindow:
    def __init__(self, root, on_success_callback):
        self.root = root
        self.on_success = on_success_callback
        
        # ログイン画面のタイトルも変更
        self.root.title("ログイン - てめえのやることTierリスト")
        self.root.geometry("400x350")
        self.root.configure(bg="#F3F6FA")
        self.root.resizable(False, False)

        tk.Label(self.root, text="🔐 認証ゲート", font=("Yu Gothic UI", 18, "bold"), bg="#F3F6FA", fg="#333").pack(pady=20)

        frame = tk.Frame(self.root, bg="#F3F6FA")
        frame.pack(pady=10, padx=40, fill="x")

        tk.Label(frame, text="メールアドレス:", bg="#F3F6FA", font=("Yu Gothic UI", 11)).pack(anchor="w")
        self.email_entry = tk.Entry(frame, font=("Yu Gothic UI", 11))
        self.email_entry.pack(fill="x", pady=(0, 15))

        tk.Label(frame, text="パスワード:", bg="#F3F6FA", font=("Yu Gothic UI", 11)).pack(anchor="w")
        self.pass_entry = tk.Entry(frame, font=("Yu Gothic UI", 11), show="*")
        self.pass_entry.pack(fill="x", pady=(0, 20))

        btn_frame = tk.Frame(self.root, bg="#F3F6FA")
        btn_frame.pack(fill="x", padx=40)
        btn_frame.grid_columnconfigure(0, weight=1, uniform="g2")
        btn_frame.grid_columnconfigure(1, weight=1, uniform="g2")

        tk.Button(btn_frame, text="🔑 ログイン", bg="#2196F3", fg="white", font=("Yu Gothic UI", 10, "bold"), pady=5, command=self.handle_login).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(btn_frame, text="📝 新規登録", bg="#4CAF50", fg="white", font=("Yu Gothic UI", 10, "bold"), pady=5, command=self.handle_register).grid(row=0, column=1, padx=5, sticky="ew")

    def handle_login(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not email or not password:
            messagebox.showwarning("入力エラー", "メールアドレスとパスワードを入力してください。")
            return
        if AuthService.login_user(email, password): self.on_success()
        else: messagebox.showerror("ログイン失敗", "メールアドレス、またはパスワードが間違っています。")

    def handle_register(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not email or not password:
            messagebox.showwarning("入力エラー", "登録するメールアドレスとパスワードを入力してください。")
            return
        if len(password) < 4:
            messagebox.showwarning("セキュリティ", "パスワードは4文字以上で入力してください。")
            return
        success, msg = AuthService.register_user(email, password)
        if success: messagebox.showinfo("成功", msg)
        else: messagebox.showerror("エラー", msg)

# -------------------------------
# メイン画面
# -------------------------------
class TierTodoApp:
    def __init__(self, root):
        self.root = root
        # 【修正】メインウィンドウのタイトル
        self.root.title("てめえのやることTierリスト")
        self.root.geometry("900x750")
        self.root.configure(bg="#F3F6FA")
        self.root.resizable(False, False)

        self.manager = TaskManager()
        self.current_list_tasks = {"S": [], "A": [], "B": [], "C": []}
        self.is_refreshing = False
        
        self.selected_tier = "S"
        self.tier_buttons = {}

        # タイトル & 進捗バー
        title_frame = tk.Frame(self.root, bg="#F3F6FA")
        title_frame.pack(pady=10, fill="x", padx=20)

        # 【修正】画面左上のタイトルロゴのテキストを変更
        title = tk.Label(title_frame, text="🔥 てめえのやることTierリスト", font=("Yu Gothic UI", 20, "bold"), bg="#F3F6FA", fg="#333333")
        title.pack(side="left")

        progress_frame = tk.Frame(title_frame, bg="#F3F6FA")
        progress_frame.pack(side="right")
        self.progress_label = tk.Label(progress_frame, text="進捗: 0%", font=("Yu Gothic UI", 10, "bold"), bg="#F3F6FA")
        self.progress_label.pack(anchor="e")
        self.progress_bar = ttk.Progressbar(progress_frame, orient="horizontal", length=200, mode="determinate")
        self.progress_bar.pack()

        # 操作パネル
        control_frame = tk.LabelFrame(self.root, text="操作パネル", font=("Yu Gothic UI", 10), bg="#F3F6FA", padx=10, pady=10)
        control_frame.pack(pady=5, fill="x", padx=20)
        
        control_frame.grid_columnconfigure(1, weight=3)
        control_frame.grid_columnconfigure(3, weight=2)

        # タスク名入力
        tk.Label(control_frame, text="タスク名:", bg="#F3F6FA", font=("Yu Gothic UI", 11)).grid(row=0, column=0, padx=5, sticky="w")
        self.task_entry = tk.Entry(control_frame, font=("Yu Gothic UI", 11))
        self.task_entry.grid(row=0, column=1, padx=5, sticky="ew")

        # Tier選択テーブルパネル
        tk.Label(control_frame, text="追加先Tier:", bg="#F3F6FA", font=("Yu Gothic UI", 11)).grid(row=0, column=2, padx=5, sticky="w")
        
        tier_select_frame = tk.Frame(control_frame, bg="#F3F6FA")
        tier_select_frame.grid(row=0, column=3, padx=5, sticky="w")
        
        for idx, t_name in enumerate(["S", "A", "B", "C"]):
            btn = tk.Button(
                tier_select_frame, 
                text=t_name, 
                font=("Yu Gothic UI", 11, "bold"), 
                width=4,
                bd=2,
                relief="groove",
                command=lambda t=t_name: self.change_tier_selection(t)
            )
            btn.grid(row=0, column=idx, padx=2)
            self.tier_buttons[t_name] = btn

        # 並び替え
        tk.Label(control_frame, text="並び替え:", bg="#F3F6FA", font=("Yu Gothic UI", 11)).grid(row=0, column=4, padx=5, sticky="w")
        self.sort_var = tk.StringVar(value="Tier順")
        self.sort_box = ttk.Combobox(control_frame, textvariable=self.sort_var, values=["Tier順", "状態順", "追加順（逆）"], width=10, state="readonly", font=("Yu Gothic UI", 11))
        self.sort_box.grid(row=0, column=5, padx=5)
        self.sort_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_all_lists())

        self.update_tier_button_ui()

        # アクションボタンフレーム
        btn_frame = tk.Frame(control_frame, bg="#F3F6FA")
        btn_frame.grid(row=1, column=0, columnspan=6, pady=(15, 0), sticky="ew")
        for col in range(5):
            btn_frame.grid_columnconfigure(col, weight=1, uniform="group1")

        tk.Button(btn_frame, text="➕ 追加", bg="#4CAF50", fg="white", font=("Yu Gothic UI", 10, "bold"), width=1, pady=4, command=self.add_task).grid(row=0, column=0, padx=3, sticky="ew")
        tk.Button(btn_frame, text="✏️ 編集確定", bg="#2196F3", fg="white", font=("Yu Gothic UI", 10, "bold"), width=1, pady=4, command=self.edit_task).grid(row=0, column=1, padx=3, sticky="ew")
        tk.Button(btn_frame, text="✅ 選択して完了", bg="#FF9800", fg="white", font=("Yu Gothic UI", 10, "bold"), width=1, pady=4, command=self.complete_selected_tasks).grid(row=0, column=2, padx=3, sticky="ew")
        tk.Button(btn_frame, text="🚮 選択して削除", bg="#F44336", fg="white", font=("Yu Gothic UI", 10, "bold"), width=1, pady=4, command=self.delete_selected_tasks).grid(row=0, column=3, padx=3, sticky="ew")
        tk.Button(btn_frame, text="🧹 完了済を一括消去", bg="#795548", fg="white", font=("Yu Gothic UI", 10, "bold"), width=1, pady=4, command=self.delete_completed_tasks).grid(row=0, column=4, padx=3, sticky="ew")

        # 4分割 Tier表示エリア
        main_list_frame = tk.Frame(self.root, bg="#F3F6FA")
        main_list_frame.pack(pady=10, fill="both", expand=True, padx=20)

        self.listboxes = {}
        tiers_layout = [("S", 0, 0), ("A", 0, 1), ("B", 1, 0), ("C", 1, 1)]
        for tier_name, row_idx, col_idx in tiers_layout:
            frame = tk.LabelFrame(main_list_frame, text=f" 【 {tier_name} Tier 】 ", font=("Yu Gothic UI", 12, "bold"), bg="#F3F6FA", fg=TIER_COLORS[tier_name]["fg"])
            frame.grid(row=row_idx, column=col_idx, padx=8, pady=8, sticky="nsew")
            lb = tk.Listbox(frame, width=42, height=10, font=("Yu Gothic UI", 11), activestyle="none", 
                            selectbackground="#B0BEC5", selectforeground="black", exportselection=False, selectmode=tk.MULTIPLE)
            lb.pack(side="left", fill="both", expand=True, padx=5, pady=5)
            sb = tk.Scrollbar(frame, orient="vertical", command=lb.yview)
            sb.pack(side="right", fill="y")
            lb.config(yscrollcommand=sb.set)
            lb.bind("<<ListboxSelect>>", lambda event, t=tier_name: self.on_select(event, t))
            self.listboxes[tier_name] = lb

        main_list_frame.grid_rowconfigure(0, weight=1)
        main_list_frame.grid_rowconfigure(1, weight=1)
        main_list_frame.grid_columnconfigure(0, weight=1)
        main_list_frame.grid_columnconfigure(1, weight=1)
        self.refresh_all_lists()

    def change_tier_selection(self, tier_name):
        self.selected_tier = tier_name
        self.update_tier_button_ui()

    def update_tier_button_ui(self):
        for t_name, btn in self.tier_buttons.items():
            if t_name == self.selected_tier:
                btn.config(bg=TIER_COLORS[t_name]["bg"], fg=TIER_COLORS[t_name]["fg"], relief="sunken", bd=3)
            else:
                btn.config(bg="#E0E0E0", fg="#666666", relief="groove", bd=2)

    def get_all_selected_tasks(self):
        selected_tasks = []
        for tier_name, lb in self.listboxes.items():
            for idx in lb.curselection():
                selected_tasks.append(self.current_list_tasks[tier_name][idx])
        return selected_tasks

    def add_task(self):
        title = self.task_entry.get().strip()
        if title == "": return
        self.manager.add_task(title, self.selected_tier)
        self.task_entry.delete(0, tk.END)
        self.refresh_all_lists()

    def delete_selected_tasks(self):
        targets = self.get_all_selected_tasks()
        if not targets: return
        if messagebox.askyesno("選択して削除", f"選択された {len(targets)} 件のタスクを削除しますか？"):
            self.manager.delete_tasks(targets)
            self.task_entry.delete(0, tk.END)
            self.refresh_all_lists()

    def complete_selected_tasks(self):
        targets = self.get_all_selected_tasks()
        if not targets: return
        self.manager.toggle_complete_tasks(targets)
        self.refresh_all_lists()

    def edit_task(self):
        targets = self.get_all_selected_tasks()
        if len(targets) != 1: return
        title = self.task_entry.get().strip()
        if title == "": return
        self.manager.edit_task(targets[0], title, self.selected_tier)
        self.task_entry.delete(0, tk.END)
        self.refresh_all_lists()

    def delete_completed_tasks(self):
        if messagebox.askyesno("一括削除", "完了したタスクをすべて削除しますか？"):
            self.manager.delete_completed()
            self.task_entry.delete(0, tk.END)
            self.refresh_all_lists()

    def refresh_all_lists(self):
        self.is_refreshing = True
        sort_mode = self.sort_var.get()
        for tier_name, listbox in self.listboxes.items():
            listbox.delete(0, tk.END)
            tasks = self.manager.get_filtered_and_sorted_tasks(tier_name, sort_mode)
            self.current_list_tasks[tier_name] = tasks
            for idx, task in enumerate(tasks):
                mark = "✓" if task.completed else "□"
                listbox.insert(tk.END, f" {mark} {task.title}")
                if task.completed:
                    listbox.itemconfig(idx, bg=TIER_COLORS["DONE"]["bg"], fg=TIER_COLORS["DONE"]["fg"])
                else:
                    listbox.itemconfig(idx, bg=TIER_COLORS[tier_name]["bg"], fg=TIER_COLORS[tier_name]["fg"])
        percent, text = self.manager.get_progress_data()
        self.progress_bar["value"] = percent
        self.progress_label.config(text=f"進捗: {percent}% ({text})")
        self.is_refreshing = False

    def on_select(self, event, tier_name):
        if self.is_refreshing: return
        lb = self.listboxes[tier_name]
        selected_indices = lb.curselection()
        if not selected_indices: return
        selected_task = self.current_list_tasks[tier_name][selected_indices[-1]]
        self.task_entry.delete(0, tk.END)
        self.task_entry.insert(0, selected_task.title)
        self.selected_tier = selected_task.tier
        self.update_tier_button_ui()

def start_main_app():
    global login_root
    login_root.destroy()
    main_root = tk.Tk()
    app = TierTodoApp(main_root)
    main_root.mainloop()

if __name__ == "__main__":
    login_root = tk.Tk()
    login_window = LoginWindow(login_root, on_success_callback=start_main_app)
    login_root.mainloop()