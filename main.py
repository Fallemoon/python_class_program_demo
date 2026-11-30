"""学习打卡 —— 最小 demo。

只用了三个库：
    tkinter  —— 做界面
    json     —— 存数据
    datetime —— 处理日期

运行方法：先进入本文件夹（数据文件用的是相对路径），再执行
    python main.py

第一次运行会自动创建 records.json，内容是空列表 []。
"""

import json
import tkinter as tk
from datetime import date
from tkinter import ttk

FILE = "records.json"


# ==================== 数据部分：读文件 / 写文件 ====================

def load_records():
    """读出全部记录；文件还不存在时返回空列表。"""
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def add_record(study_date, subject, minutes):
    """把一条记录追加进 json 文件。"""
    records = load_records()
    records.append({
        "study_date": study_date,
        "subject": subject,
        "minutes": minutes,
    })
    with open(FILE, "w", encoding="utf-8") as f:     # "w" 是覆盖写，所以整份重写
        json.dump(records, f, ensure_ascii=False, indent=2)


# ==================== 界面部分：窗口 + 两个页面 ====================

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("学习打卡")
        self.geometry("560x420")

        # 两个页面用标签页装起来
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=6, pady=6)

        self.add_page = ttk.Frame(tabs, padding=14)     # 页面 1：登记
        self.list_page = ttk.Frame(tabs, padding=14)    # 页面 2：显示
        tabs.add(self.add_page, text="登记学习时间")
        tabs.add(self.list_page, text="学习记录")

        self.build_add_page()
        self.build_list_page()
        self.refresh()                                  # 打开就显示已有记录

    # ---------- 页面 1：登记学习时间 ----------

    def build_add_page(self):
        ttk.Label(self.add_page, text="日期（年-月-日）").grid(row=0, column=0, sticky="w", pady=6)
        self.date_entry = ttk.Entry(self.add_page, width=16)
        self.date_entry.insert(0, date.today().isoformat())     # 默认今天
        self.date_entry.grid(row=0, column=1, pady=6)

        ttk.Label(self.add_page, text="学习内容").grid(row=1, column=0, sticky="w", pady=6)
        self.subject_entry = ttk.Entry(self.add_page, width=22)
        self.subject_entry.grid(row=1, column=1, pady=6)

        ttk.Label(self.add_page, text="时长（分钟）").grid(row=2, column=0, sticky="w", pady=6)
        self.minutes_entry = ttk.Entry(self.add_page, width=16)
        self.minutes_entry.grid(row=2, column=1, pady=6)

        ttk.Button(self.add_page, text="保存", command=self.on_save).grid(
            row=3, column=1, sticky="w", pady=12
        )

        self.tip = ttk.Label(self.add_page, text="")            # 成功/失败的提示
        self.tip.grid(row=4, column=0, columnspan=2, sticky="w")

    def on_save(self):
        study_date = self.date_entry.get().strip()
        subject = self.subject_entry.get().strip()
        minutes = self.minutes_entry.get().strip()

        try:
            date.fromisoformat(study_date)                      # 格式不对会抛异常
        except ValueError:
            self.tip.config(text="日期请写成 2026-11-30 这样")
            return
        if subject == "":
            self.tip.config(text="学习内容不能空")
            return
        if not minutes.isdigit() or int(minutes) == 0:          # 排除空、负数、字母、0
            self.tip.config(text="时长请填大于 0 的整数")
            return

        add_record(study_date, subject, int(minutes))
        self.tip.config(text=f"已保存：{study_date} {subject} {minutes} 分钟")
        self.subject_entry.delete(0, "end")                     # 清空内容，保留日期
        self.minutes_entry.delete(0, "end")
        self.refresh()

    # ---------- 页面 2：学习记录 ----------

    def build_list_page(self):
        self.total_label = ttk.Label(self.list_page, text="")
        self.total_label.pack(anchor="w", pady=(0, 8))

        self.tree = ttk.Treeview(
            self.list_page,
            columns=("study_date", "subject", "minutes"),
            show="headings",
            height=9,
        )
        for name, title, width in (("study_date", "日期", 120),
                                   ("subject", "学习内容", 220),
                                   ("minutes", "时长（分钟）", 110)):
            self.tree.heading(name, text=title)
            self.tree.column(name, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True)

        ttk.Button(self.list_page, text="刷新", command=self.refresh).pack(anchor="w", pady=10)

    def refresh(self):
        records = load_records()
        self.tree.delete(*self.tree.get_children())             # 先清空旧行
        for record in sorted(records, key=lambda r: r["study_date"], reverse=True):
            self.tree.insert("", "end", values=(
                record["study_date"], record["subject"], record["minutes"]))
        total = sum(record["minutes"] for record in records)
        self.total_label.config(text=f"合计：{total} 分钟，共 {len(records)} 条")


if __name__ == "__main__":
    App().mainloop()
