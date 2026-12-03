# Project log / 项目日志

These initial entries were reconstructed on 2026-12-03 from our recorded discussion, not written contemporaneously. They describe design work, not completed hardware experiments. Please correct them if your team's actual progress differs.
以下历史条目于 2026-12-03 根据已有讨论追记，记录的是设计工作，不是已完成的实物实验；如团队实际情况不同，请修正。

## 2026-12-03 — Set up a simple project log / 建立简单日志

What was done / 做了什么:
- Reviewed the project's requirements, proposed architecture and known status.
- Chose two main documents: README for the overview and LOG for progress; keep existing diagrams in hardware.
- Created the personal repository `ZhouYi66-6/ELEC281-project`; initial file upload is being prepared.
- 整理项目要求、方案和已知状态；决定使用 README、LOG 两个主要文件及一个已有图纸文件夹；个人 GitHub 仓库已建立，准备上传初始文件。

What was found / 发现:
- The existing design is provisional. Sensor/servo/supply models and actual wiring still need confirmation.
- No radar measurements, successful radar build, or hardware demonstration are recorded here.
- 器件与实际接线仍待确认，没有可记录为成功的雷达测试结果。

Evidence / 证据:
- [Component wiring draft](hardware/physical-wiring-verified.png)
- [Schematic draft](hardware/ultrasonic-sonar-wiring.pdf)

Next / 下一步:
- Upload the reviewed files to the new personal repository.
- Confirm actual component models before implementing or powering the circuit.
- 向个人仓库上传核对后的文件；确认器件后再开始接线与实现。

## 2026-11-27 — Check the wiring illustration / 检查接线示意图

What was done / 做了什么:
- Prepared a vector component-wiring illustration alongside the earlier schematic.
- Discussed sensor ECHO voltage division and separate servo signal/power/ground connections.
- 绘制矢量模块连接示意，讨论 ECHO 分压和舵机三线连接。

What was found / 发现:
- Two AI-generated previews contained incorrect connections and were rejected; do not use them.
- The final vector diagram is still a draft, based on assumed HC-SR04/SG90 models. It does not identify exact breadboard holes or board-header positions.
- 两张 AI 预览存在接线错误，已弃用；最终矢量图仍是待确认型号的草稿，不是精确孔位图。

Evidence / 证据:
- [Final component illustration](hardware/physical-wiring-verified.png)

Next / 下一步:
- Check physical module labels and supply ratings; do not treat the drawing as hardware validation.
- 核对实物型号、引脚和电源；图纸检查不等于硬件测试。

## 2026-11-26 — Understand the brief and propose a design / 理解作业并提出方案

What was done / 做了什么:
- Read the Mini-Challenge 3 brief and drafted the CDIO plan.
- Split Design into high-level system analysis, hardware design and software design.
- Proposed ESP32-S3 + ultrasonic sensor + positional servo + USB computer display.
- 阅读作业并起草 CDIO；拆分总体、硬件和软件设计，提出电脑串口显示方案。

What was found / 发现:
- The system is sonar, using sound rather than radar radio waves.
- The core display may run on a computer; phone integration is optional.
- A useful modelling/simulation activity and testing evidence are required, not merely an animation.
- 这是声呐；电脑显示可满足核心要求；需要建模和测试证据，手机属于可选扩展。

Design decisions / 设计决定:
- Start with USB serial, then consider phone features after the core works.
- Separate the new project from the earlier spectrum project.
- Mark stale/missing data rather than presenting it as a clear area.
- 先做 USB 版本，独立保存项目，明确显示过期或无效数据。

Next / 下一步:
- Identify parts, test stationary ranging, then test the servo independently.
- 确认器材，先固定测距，再单独测试舵机。

---

## YYYY-MM-DD — Session title / 本次主题

Copy this template for the next session; do not count it as a completed entry.
复制下面模板记录新实验；模板不是已完成记录。

What was done / 做了什么:
- ...

What was found / 发现或问题:
- ...

Evidence / 照片、数据、代码或测试结果:
- ...

Next / 下一步:
- ...
