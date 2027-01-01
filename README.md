# Launcher 1.0.0

ผมทำโปรแกรมชื่อ Launcher ไว้ใช้เองทุกวัน ตอนนี้แจกทั้งโปรแกรมและ source code ให้ลองกันได้แล้วครับ

มันคือหน้าเว็บในเครื่องเราเอง ที่รวมทุกโปรแกรมที่กำลังทำไว้หน้าเดียว แล้วใช้ Claude Code เป็น tab ได้เลย พร้อม skill 561 ตัวและคำสั่ง x

ใช้กับ Windows 10/11 และต้องมีบัญชี Claude ของตัวเอง มีคู่มือกับวิดีโอทั้งไทยและอังกฤษ ถ้าติดตรงไหน แจ้งได้ที่แท็บ Issues

**English:** I built Launcher for my own daily work, and you can try it now, source included. It is one page on your own Windows PC for all your programs: start and stop them, read their logs, and use Claude Code in tabs, with 561 skills and x commands. Unzip, double-click `setup.cmd` and follow the page (if Windows says the publisher is unknown, press Run). You need your own Claude account. `MANUAL.html` has the full guide with videos. The installer and the program follow your browser language (Thai / English), with a button to switch.

## อ่านก่อนโหลด / Read before you download
- **ไม่เหมาะให้มือใหม่เอาไปใช้กับงานจริง** แต่เอา source ไปศึกษาและแก้ไขเองได้เต็มที่ · *Not meant for beginners to use on real work, but the source is yours to study and change*
- **ใช้ฟรี แต่ใช้ด้วยความเสี่ยงของตัวเอง** ถ้าเกิดความเสียหายผมไม่รับผิดชอบ ควร backup งานก่อนใช้ · *Free, as is: I take no responsibility for any damage, so back up first*
- **ห้ามนำไปขายหรือเผยแพร่ต่อเพื่อหากำไร** · *Do not sell it or pass it on for profit*
- **เครดิต:** แนวคิดและไอเดียบางส่วนได้มาจากนายอาร์ม · *Credit: some of the concepts and ideas come from Nai Arm*

### [⬇ ดาวน์โหลด / Download launcher.zip](../../releases/latest/download/launcher.zip)
รุ่นล่าสุด ประมาณ 19 MB แตก ZIP แล้วดับเบิลคลิก `setup.cmd` · *Latest version, about 19 MB: unzip, then double-click `setup.cmd`*

**[📊 ผลวัดของแต่ละแบบ / Measured results: RESULTS.html](../../releases/latest/download/RESULTS.html)** หน้าเดียว โหลดแล้วเปิดใน browser ได้เลย · *one page, download it and open it in your browser*

![หน้าแรกของ Launcher](Launcher/web/help/img-main.jpg)

## สิ่งที่ผมใช้บ่อยที่สุด / What I use most
- **ทุกโปรแกรมในหน้าเดียว** เปิด ปิด ดู log ไม่มีหน้าต่างดำเต็มจอ สร้างโปรแกรมใหม่พร้อมพอร์ตและ checklist · *All programs on one page: start, stop, logs, new ones with ports and a checklist*
- **Claude Code เป็น tab** Claude ถามอะไรก็กดปุ่มตอบ ไม่ต้องอ่านใน terminal แนบรูปได้ · *Claude Code in tabs: answer its questions with buttons, attach pictures, Thai and English*
- **หน้า Flow** เห็นสดๆ ว่า agent ตัวไหนทำอะไรอยู่ · *Live Flow page: which agent is doing what*
- **งานยาวๆ ด้วยปุ่มเดียว** แล้วกลับมาดูผลทีหลัง บทสนทนายาวเกิน Claude ก็ย่อแล้วทำต่อเอง · *Long runs with one button: Claude goes on by itself after the conversation was summarised*
- **ตัวกันลบ** หยุดคำสั่งลบของ Claude จนกว่าคุณจะพิมพ์คำยืนยันของคุณเอง กันพลาดได้ แต่ยังควรมี backup · *Deletion guard with your own confirmation word*
- **นับการใช้คำสั่ง** token และเวลาจริงของคุณ · *Command usage: your own tokens and minutes*

![หน้า Flow](Launcher/web/help/7-flow.jpg)

## สามแบบการทำงาน และผลที่วัดได้ / Three ways of working, measured
โจทย์เดียวกัน ตรวจด้วยเฉลยชุดเดียวกัน 31 ธ.ค. 2026 ทุกแบบได้ตัวเลขถูกครบ · *Same order, same checks; every way got all figures right*

| สร้างโปรแกรมวางแผนวัตถุดิบ / Material planning program | เวลา / Time | Token | ราคา / Price | ข้อมูลเสีย 24 แบบ พลาด / Failed on 24 kinds of broken data* |
|---|---|---|---|---|
| `/xsuperagent` ทำคนเดียว มีผู้ตรวจ / one worker, checked | 15.8 min | 0.91 M | $3.68 | 1, 2 |
| `/xprojectmanager` ทีมโปรแกรม / programming team | 28.6 min | 1.66 M | $6.75 | 0, 0 |
| สั่ง Claude ตรงๆ / Claude directly | 16.1 min | 0.86 M | $3.45 | 4, 3 |

\* วัดกับอีกโจทย์หนึ่ง (หน้ารายงาน) 2 รอบ · *measured with another order (a report page), two rounds*
แต่ละช่องทำครั้งเดียว ใช้เป็นแนวทาง ไม่ใช่ข้อสรุป ตารางเต็มและงานค้นคว้าอยู่ใน `RESULTS.html` · *Each cell was run once: a guide, not proof. Full tables, research included, are in `RESULTS.html`.*

## ติดตั้ง
1. [ดาวน์โหลด ZIP](../../releases/latest/download/launcher.zip) แล้วแตกไฟล์ หรือใช้ `git clone` จากนั้นดับเบิลคลิก `setup.cmd` ถ้า Windows ถามว่าไม่รู้จักผู้เผยแพร่ ให้กด Run
2. ทำตามหน้าเว็บ: เลือกโฟลเดอร์ติดตั้ง โฟลเดอร์โปรเจกต์ ตัวเลือก skill และการลบ
3. เปิดจาก Start Menu พิมพ์ `Launcher`

ต้องมี Python 3.10+, PowerShell 7 และ Claude Code ถ้ายังไม่มี Python ตัวติดตั้งจะเสนอลงให้ ส่วนที่เหลือหน้าแรกตรวจให้และบอกคำสั่งลง

**คู่มือพร้อมวิดีโอ:** ดับเบิลคลิก `MANUAL.html` (อ่านก่อนติดตั้งได้) หรือกดปุ่ม "วิธีใช้" ในโปรแกรม

## ใช้งานต่อ
- **Skill:** ปุ่ม Skill ทั้งหมด ใช้ค้นหา อ่าน และแก้ไข
- **ปรับตัวเลือก:** ปุ่มปรับตัวเลือกใน Launcher หรือรัน `setup.cmd` แล้วเลือกโฟลเดอร์เดิม
- **โฟลเดอร์โปรเจกต์:** ปุ่มโฟลเดอร์โปรเจกต์ มีได้หลายที่ เปิด/ปิดได้ตลอด
- **อัปเดต:** โหลดรุ่นใหม่ (หรือ `git pull`) แล้วรัน `setup.cmd` เลือกโฟลเดอร์เดิม ตัวเลือกเดิมยังอยู่ ไฟล์โปรแกรมที่คุณแก้เองจะถูกแทนด้วยรุ่นใหม่ โดยตัวเดิมเก็บไว้ใน `backup\`
- **เลิกใช้:** รัน `Launcher\docs\stop.ps1` แล้วลบโฟลเดอร์ติดตั้งกับทางลัด Launcher ใน Start Menu โฟลเดอร์โปรเจกต์ไม่เกี่ยวข้อง

`.claude` เดิมในเครื่องไม่ถูกแก้ ชุดนี้มีผลเฉพาะ claude ที่เปิดจาก Launcher หรือจาก `kit\claude.ps1`

## พัฒนาต่อ
| ที่ | คืออะไร |
|---|---|
| `Launcher\` | เซิร์ฟเวอร์ (`launcher.py`, `webterm.py`) และหน้าเว็บ (`web\`) ไม่มีขั้นตอน build |
| `tools\` | checklist, start/stop, พอร์ต, ตัวกันลบ, คำสั่ง x |
| `kit-src\`, `library\` | ต้นฉบับ skill, agent และ hook ที่ตัวติดตั้งนำไปสร้างเป็น `kit\` |
| `setup\` | ตัวติดตั้ง `manifest.json` คือรายการทั้งหมดที่เลือกได้ |

ติดตั้งลงในโฟลเดอร์ที่ clone มาได้เลย แล้วแก้ไฟล์ในนั้น จากนั้น กดปุ่ม Restart
รัน test: `.venv\Scripts\python -m pip install pytest` แล้ว `.venv\Scripts\python -m pytest Launcher\tests`

ปลอดภัย: เซิร์ฟเวอร์ฟังเฉพาะ `127.0.0.1` และไม่มีระบบ login อย่าเปิดให้เครื่องอื่นเข้า

## เงื่อนไขการใช้ / License
ใช้ แก้ และแจกต่อได้ฟรีเมื่อไม่ใช่เพื่อการค้า (PolyForm Noncommercial 1.0.0 ใน `LICENSE.md`) · *Free to use, change and share for noncommercial purposes.*
ไม่เกี่ยวข้องกับ Anthropic และไม่มี Claude Code รวมมาให้ · *Not affiliated with Anthropic; Claude Code is not included.* (`THIRD-PARTY.md`)
