# ELEC281 Ultrasonic Sonar / 超声波扫描项目

A simple personal project log for Mini-Challenge 3. / 用来记录我的设计、学习和实验。

GitHub: https://github.com/ZhouYi66-6/ELEC281-project

Current status: design draft; radar hardware and firmware have not been tested in the recorded work.
当前阶段：设计草稿。已记录的工作尚未包含雷达实物测试或雷达固件。

## Where to look / 看哪里

- [LOG.md](LOG.md): dated progress, questions and next steps / 按日期记录进度、问题和下一步。
- [Wiring illustration](hardware/physical-wiring-verified.png): draft component connections / 实物外观接线示意草稿。
- [Schematic PDF](hardware/ultrasonic-sonar-wiring.pdf): draft electrical connections / 原理连接图草稿。

The `hardware` folder contains the existing illustrations and their generating scripts. There is no need to read every file: start with the two links above.
`hardware` 保存已有图纸和生成脚本。无需逐个查看，先看上面两个图纸链接即可。

## What we are building / 要做什么

Servo points sensor -> ultrasonic distance measurement -> ESP32 associates angle, distance and time -> USB serial -> computer display.
舵机改变方向 → 超声波测距 → ESP32 关联角度、距离与时间 → USB 串口 → 电脑显示。

Core requirements: real measurements, correct angle association, meaningful display updates, testing evidence, and an explanation of limitations. Include a useful simulation/modelling activity. Phone integration is optional.
核心要求：真实测量、方向对应、合理更新、测试证据及局限说明；包含有价值的仿真/建模。手机扩展可选。

## Hardware / 硬件

- Confirmed board: Freenove ESP32-S3-WROOM N8R8, FNK0085.
- Assumed sensor: HC-SR04 — actual model not yet confirmed.
- Assumed positional servo: SG90 — actual model not yet confirmed.
- External regulated supply and mechanical mount: to confirm.

已确认开发板；传感器、舵机、电源与支架仍需核实。

Proposed signals (not hardware-validated): GPIO39 TRIG; GPIO40 divided ECHO; GPIO38 servo PWM.
ECHO divider: sensor ECHO -> 1kΩ -> J -> GPIO40; J -> 1.5kΩ -> GND.
External regulated 5V powers sensor and servo; all grounds common; ESP32 powered by USB.
Do not connect raw 5V ECHO to GPIO or join external +5V to board 5V/3V3 in this arrangement.

图纸中的 `verified` 仅指图形连线经过检查，不代表经过实物测试；不是精确排针位置或面包板孔位图。确认型号及电气兼容性后再接线通电。
The word `verified` in the illustration filename refers to a drawing check, not hardware validation. Follow actual module labels, not illustrated board pin locations.

## Next / 下一步

1. Confirm sensor, servo and supply models / 确认器件与电源型号。
2. Test stationary distance against a ruler / 固定测距并与尺子比较。
3. Test servo separately / 单独测试舵机。
4. Integrate scanning, serial data and display / 整合扫描、串口与显示。
5. Model data expiry and test actual behaviour / 建模数据过期规则并实测。

Do not treat a missing echo as an empty/safe area. This is an educational prototype, not a safety device.
无回波不代表区域安全；这是教学原型，不是安全设备。

## How to update / 怎么更新

After a session, add one entry to LOG.md: what was done, what was found, evidence, and the next step. Write “not tested” if no measurement was made. Add individual photos/data only as they become available.
每次课后在 LOG.md 增加一段：做了什么、发现什么、证据、下一步。没有测试就写“未测试”，有了照片和数据再添加。

Prepared with ChatGPT/Codex assistance from the project discussion. Initial historical notes were reconstructed on 2026-12-03 and require the student's review. Do not imply hardware results or personal contributions that have not been verified.
由 ChatGPT/Codex 辅助整理；历史记录于 2026-12-03 根据已有讨论追记，需本人核对，不代表已证实的硬件结果或个人贡献。
