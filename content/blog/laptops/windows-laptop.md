---
title: 'Everyday Windows laptop: find out what you have'
description: 'Five checks that tell you what an everyday Windows laptop can still do.'
date: 2026-12-25T06:04:00-07:00
---

An everyday laptop is rarely exciting on paper. It is still worth ten minutes to learn what is inside, because that decides whether it needs a small upgrade, a clean-up or a new owner.

## 1. Read the processor name

Open **Settings**, then **System**, then **About**. The processor and the memory are both listed there.

The letter "i" matters. In June 2023 Intel announced it was dropping it, so "Core i3" is the older style of name and "Core 3" is the newer one. In both, a higher number in the family means a faster tier.

## 2. See how the memory is doing

Right-click the taskbar, open **Task Manager** and look at **Performance**, then **Memory**, while your usual programs are open. If it is nearly full, more memory or fewer programs will help more than anything else.

## 3. Check the type of disk

In the same place, click the disk. It is labeled **SSD** or **HDD**. An HDD is a spinning disk, and swapping it for an SSD is usually the change you notice most on an old laptop.

## 4. Ask Windows about the battery

Open Command Prompt and run:

```
powercfg /batteryreport /output "%USERPROFILE%\battery.html"
```

Open `battery.html` from your user folder. Compare "Design capacity" with "Full charge capacity". The gap is what the battery has lost with age.

## 5. Check that it still gets updates

Microsoft ended support for Windows 10 on October 14, 2025. Open **Windows Update** in Settings. If the laptop can run Windows 11, the upgrade is offered there for free. If it can't, Microsoft offers personal PCs security-only updates until October 12, 2027.

## Sources

- [Engadget: Intel drops the i from its processor names](https://www.engadget.com/intel-drops-i-processor-branding-after-15-years-introduces-ultra-for-higher-end-chips-130100277.html)
- [Microsoft: powercfg command line options](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options)
- [Microsoft: End of support for Windows 10](https://www.microsoft.com/en-us/windows/end-of-support)
