# -*- coding: utf-8 -*-
import sys
import math
import os
from datetime import datetime
from dateutil.relativedelta import relativedelta

# 引入 tkinter 模块
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class RetirementCalculatorTK:
    def __init__(self, root):
        self.root = root
        self.root.title('最新法定延迟退休年龄计算器 (2025新规)')
        self.root.geometry('550x580')  # 稍微放宽了一点整体窗口尺寸，视觉更舒适
        self.root.resizable(False, False) # 固定窗口大小
        
        # ==================== 设置左上角图标 ====================
        icon_name = 'icon.png'
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(base_path, icon_name)
        
        if os.path.exists(icon_path):
            try:
                img = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(True, img)
            except Exception as e:
                try:
                    self.root.wm_iconbitmap(icon_path)
                except:
                    pass
        # ========================================================

        # 整体美化样式
        style = ttk.Style()
        style.configure('TLabel', font=('Microsoft YaHei', 10))
        style.configure('TButton', font=('Microsoft YaHei', 11, 'bold'))
        style.configure('TCombobox', font=('Microsoft YaHei', 10))

        # 主容器
        main_frame = ttk.Frame(root, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 让配置容器的第二列（控件列）拥有拉伸权重，保证左右撑满
        main_frame.columnconfigure(1, weight=1)

        # 1. 人群类型选择
        ttk.Label(main_frame, text='职工类型：').grid(row=0, column=0, sticky=tk.W, pady=10)
        self.type_combo = ttk.Combobox(main_frame, state="readonly")
        self.type_combo['values'] = (
            '男职工 (原60岁退休)',
            '原法定退休年龄55周岁的女职工 (如女干部/高技能人才)',
            '原法定退休年龄50周岁的女职工 (如女工人)'
        )
        self.type_combo.current(0)
        self.type_combo.grid(row=0, column=1, sticky=tk.EW, pady=10) # 改为 sticky=tk.EW，两端对齐

        # 2. 出生年月选择
        ttk.Label(main_frame, text='出生年月：').grid(row=1, column=0, sticky=tk.W, pady=10)
        
        date_frame = ttk.Frame(main_frame)
        date_frame.grid(row=1, column=1, sticky=tk.W, pady=10)
        
        self.year_combo = ttk.Combobox(date_frame, state="readonly", width=10)
        self.year_combo['values'] = [str(y) for y in range(1950, 2010)]
        self.year_combo.set("1980")
        self.year_combo.pack(side=tk.LEFT)
        ttk.Label(date_frame, text=' 年 ').pack(side=tk.LEFT)
        
        self.month_combo = ttk.Combobox(date_frame, state="readonly", width=6)
        self.month_combo['values'] = [f"{m:02d}" for m in range(1, 13)]
        self.month_combo.set("01")
        self.month_combo.pack(side=tk.LEFT)
        ttk.Label(date_frame, text=' 月').pack(side=tk.LEFT)

        # 3. 计算按钮
        self.calc_btn = ttk.Button(main_frame, text='开始计算', command=self.calculate_retirement)
        self.calc_btn.grid(row=2, column=0, columnspan=2, sticky="ew", pady=20)

        # 4. 结果展示区
        ttk.Label(main_frame, text='计算结果：').grid(row=3, column=0, columnspan=2, sticky=tk.W)
        
        # 优化点：去掉了写死的 width=65，改用 sticky=tk.NSEW 填满布局
        self.result_text = tk.Text(main_frame, wrap=tk.WORD, height=15, 
                                   font=('Microsoft YaHei', 10), bg='#f7f9fa', bd=1, relief="solid")
        self.result_text.grid(row=4, column=0, columnspan=2, sticky=tk.NSEW, pady=5)
        
        # 配置文本标签样式颜色
        self.result_text.tag_config('title', font=('Microsoft YaHei', 11, 'bold'), foreground='#2c3e50')
        self.result_text.tag_config('red', font=('Microsoft YaHei', 10, 'bold'), foreground='#e74c3c')
        self.result_text.tag_config('blue', font=('Microsoft YaHei', 10, 'bold'), foreground='#2980b9')
        self.result_text.tag_config('green', font=('Microsoft YaHei', 10, 'bold'), foreground='#27ae60')
        self.result_text.tag_config('bold', font=('Microsoft YaHei', 10, 'bold'))

    def calculate_retirement(self):
        # 获取用户输入
        user_type = self.type_combo.current()
        # 获取出生年月
        year = int(self.year_combo.get())
        # 获取出生月份
        month = int(self.month_combo.get())
        # 构造出生日期对象，默认日为1号
        birth_date = datetime(year, month, 1)
        
        # 根据用户类型设置基础退休年龄、最大目标退休年龄和延迟计算间隔
        base_ages = [60, 55, 50]
        # 根据新规，男职工和原法定退休年龄55周岁的女职工的最大目标退休年龄为63岁，原法定退休年龄50周岁的女职工的最大目标退休年龄为55岁
        max_target_ages = [63, 58, 55]
        # 根据新规，男职工和原法定退休年龄55周岁的女职工的延迟计算间隔为4个月，原法定退休年龄50周岁的女职工的延迟计算间隔为2个月
        delay_intervals = [4, 4, 2]
        
        # 获取基础退休年龄、最大目标退休年龄和延迟计算间隔
        base_age = base_ages[user_type]
        # 获取最大目标退休年龄
        max_target = max_target_ages[user_type]
        # 获取延迟计算间隔
        interval = delay_intervals[user_type]
        
        # 计算原本退休日期
        original_retire_date = birth_date + relativedelta(years=base_age)
        # 计算改革延迟月数
        policy_start_date = datetime(2025, 1, 1)
        
        # 如果原本退休日期早于政策开始日期，则不进行延迟计算，直接使用原本退休日期；否则按照新规计算延迟月数
        if original_retire_date < policy_start_date:
            delay_months = 0
        else:
            # 计算从政策开始日期到原本退休日期的月数差，并根据延迟计算间隔计算出需要延迟的月数，同时确保不超过最大目标退休年龄的限制
            months_diff = (original_retire_date.year - policy_start_date.year) * 12 + (original_retire_date.month - policy_start_date.month)
            # 计算出需要延迟的月数，注意加1是为了确保在达到间隔的边界时能够正确计算出需要
            delay_months = math.ceil((months_diff + 1) / interval)
            # 计算出最大允许的延迟月数，确保最终退休年龄不超过最大目标退休年龄
            max_delay = (max_target - base_age) * 12
            # 如果计算出的延迟月数超过了最大允许的延迟月数，则将延迟月数限制在最大允许的范围内
            if delay_months > max_delay:
                delay_months = max_delay

        # 计算最终退休日期和实际法定退休年龄
        final_retire_date = original_retire_date + relativedelta(months=delay_months)
        # 计算最终退休年龄的年部分
        final_age_years = base_age + (delay_months // 12)
        # 计算最终退休年龄的月部分
        final_age_months = delay_months % 12
        
        # 计算自愿弹性退休区间
        earliest_date = final_retire_date - relativedelta(years=3)
        # 如果计算出的最早退休日期早于原本退休日期，则将最早退休日期限制在原本退休日期，确保不会出现早于原本退休日期的情况
        if earliest_date < original_retire_date:
            earliest_date = original_retire_date
            
        # 计算最晚退休日期，确保不会超过最大目标退休年龄的限制
        latest_date = final_retire_date + relativedelta(years=3)
        
        # 如果计算出的最晚退休日期超过了最大目标退休年龄的限制，则将最晚退休日期限制在最大目标退休年龄的范围内
        retire_year = final_retire_date.year
        if retire_year < 2030:
            # 根据新规，2030年前退休的人员最低缴费年限要求为15年；2030年及以后退休的人员最低缴费年限要求将根据退休年份逐步提高，每6个月增加0.5年，直到达到20年的最高要求。
            min_insurance_years = 15.0
        else:
            raised_months = (retire_year - 2030 + 1) * 6
            min_insurance_years = 15.0 + (raised_months / 12)
            if min_insurance_years > 20.0:
                min_insurance_years = 20.0

        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete('1.0', tk.END)
        
        self.result_text.insert(tk.END, "【计算结果报告】\n\n", "title")
        self.result_text.insert(tk.END, "出生年月：")
        self.result_text.insert(tk.END, f"{birth_date.strftime('%Y年%m月')}\n", "bold")
        self.result_text.insert(tk.END, "原本退休时间：")
        self.result_text.insert(tk.END, f"{original_retire_date.strftime('%Y年%m月')}（满 {base_age} 周岁）\n", "bold")
        self.result_text.insert(tk.END, "---------------------------------------------------------\n")
        
        self.result_text.insert(tk.END, f"新规法定退休年月：{final_retire_date.strftime('%Y年%m月')}\n", "red")
        self.result_text.insert(tk.END, "改革延迟月数：")
        self.result_text.insert(tk.END, f"延迟了 {delay_months} 个月\n", "red")
        self.result_text.insert(tk.END, f"实际法定退休年龄：{final_age_years} 岁 {final_age_months} 个月\n", "bold")
        self.result_text.insert(tk.END, "---------------------------------------------------------\n")
        
        self.result_text.insert(tk.END, "【自愿弹性退休区间选择】\n", "blue")
        self.result_text.insert(tk.END, "自愿弹性提前退休：")
        self.result_text.insert(tk.END, f"最早可于 {earliest_date.strftime('%Y年%m月')} 申请退休\n", "bold")
        self.result_text.insert(tk.END, "自愿弹性延迟退休：")
        self.result_text.insert(tk.END, f"最晚可延至 {latest_date.strftime('%Y年%m月')} 退休\n", "bold")
        self.result_text.insert(tk.END, "---------------------------------------------------------\n")
        
        self.result_text.insert(tk.END, "该退休年份所需的社保最低缴费年限要求：")
        self.result_text.insert(tk.END, f"{min_insurance_years:.1f} 年\n", "green")
        
        # 最后将文本框设置为只读，防止用户修改计算结果
        self.result_text.config(state=tk.DISABLED)

if __name__ == '__main__':
    root = tk.Tk()
    app = RetirementCalculatorTK(root)
    root.mainloop()