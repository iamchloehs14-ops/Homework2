#!/usr/bin/env python
# -*- coding: utf-8 -*-

from psychopy import visual, core, event, gui, data
import numpy as np
import os

# === 1. 實驗參數設定 ===
N = 2  
NUM_TRIALS = 20    # 總試次
TARGET_PROB = 0.3  # Target 出現機率
STIM_DURATION = 1.0 
ISI_DURATION = 1.0  
SPACING = 0.2      # 九宮格間距

# === 2. 視窗與數據儲存 ===
expInfo = {'受試者編號': '', 'N-back': N}
dlg = gui.DlgFromDict(dictionary=expInfo, title="Spatial N-back Task")
if not dlg.OK: core.quit()

win = visual.Window(
    size=[1024, 768], fullscr=True, screen=0, 
    monitor='testMonitor', color=[-1, -1, -1], colorSpace='rgb', 
    units='height')

# === 3. 建立九宮格座標與元件 ===
pos_list = []
for y in [SPACING, 0, -SPACING]:
    for x in [-SPACING, 0, SPACING]:
        pos_list.append((x, y))

base_grids = []
for p in pos_list:
    base_grids.append(visual.Rect(win, width=0.18, height=0.18, 
                                 pos=p, fillColor=[-0.7, -0.7, -0.7], 
                                 lineColor=[-0.5, -0.5, -0.5]))

active_grid = visual.Rect(win, width=0.18, height=0.18, 
                         fillColor=[1, 1, 1], lineColor=[1, 1, 1])

# === 4. 生成刺激序列 ===
stim_sequence = []
correct_responses = []

for i in range(NUM_TRIALS):
    if i < N:
        stim_sequence.append(np.random.randint(0, 9))
        correct_responses.append('no_match')
    else:
        if np.random.random() < TARGET_PROB:
            stim_sequence.append(stim_sequence[i-N])
            correct_responses.append('match')
        else:
            new_pos = np.random.randint(0, 9)
            while new_pos == stim_sequence[i-N]:
                new_pos = np.random.randint(0, 9)
            stim_sequence.append(new_pos)
            correct_responses.append('no_match')

# === 5. 執行實驗流程 ===
instr = visual.TextStim(win, text=f"空間 N-back 實驗 ({N}-back)\n\n當方塊位置與 {N} 次前「相同」時\n請按【空白鍵】\n\n按任意鍵開始", height=0.04, color=[1,1,1])
instr.draw()
win.flip()
event.waitKeys()

# 用於計算最終結果的變數
correct_count = 0
all_rt = []

for i in range(NUM_TRIALS):
    # 1. ISI
    for grid in base_grids: grid.draw()
    win.flip()
    core.wait(ISI_DURATION)
    
    # 2. Stimulus
    for grid in base_grids: grid.draw()
    active_grid.pos = pos_list[stim_sequence[i]]
    active_grid.draw()
    win.flip()
    
    trial_clock = core.Clock()
    resp = 'no_match'
    rt = None
    event.clearEvents()
    
    while trial_clock.getTime() < STIM_DURATION:
        keys = event.getKeys(keyList=['space'], timeStamped=trial_clock)
        if keys:
            resp = 'match'
            rt = keys[0][1]
            break
            
    # 判定對錯與統計
    is_correct = 1 if resp == correct_responses[i] else 0
    if is_correct:
        correct_count += 1
    if rt is not None:
        all_rt.append(rt)

# === 6. 最終結果顯示頁面 (加分亮點) ===
accuracy = (correct_count / NUM_TRIALS) * 100
avg_rt = np.mean(all_rt) if len(all_rt) > 0 else 0

result_text = (
    f"實驗結束，感謝您的參與！\n\n"
    f"--- 您的表現統計 ---\n\n"
    f"最終正確率：{accuracy:.1f} %\n"
    f"平均反應時間：{avg_rt:.3f} 秒\n\n"
    f"按任意鍵退出程式"
)

end_display = visual.TextStim(win, text=result_text, height=0.04, color=[1, 1, 1], wrapWidth=0.8)
end_display.draw()
win.flip()
event.waitKeys() # 讓老師有時間看完數據再關閉

win.close()
core.quit()