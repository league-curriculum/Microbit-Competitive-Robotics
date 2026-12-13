---
title: Nezha brick
slug: nezha-brick
kind: part
category: Electronics
weight: 50
description: The ELECFREAKS Nezha breakout board, with the micro:bit plugged in. It drives the motors and has the sockets for the sensors and servos.
made: Bought (ELECFREAKS)
model:
  pieces:
    - {id: grey, label: Base, note: Lower case with the LEGO holes, group: Case, color: "#3a3b40", stl: nezha/parts/nezha_brick/grey.stl}
    - {id: white, label: Top, note: "Upper case, ridge, button housing", group: Case, color: "#d7d5cb", stl: nezha/parts/nezha_brick/white.stl}
    - {id: jack, label: 4P4C sockets, note: "J1–J4, IIC, M1–M4", group: Sockets, color: "#7e8289", stl: nezha/parts/nezha_brick/jack.stl}
    - {id: jack_dark, label: Socket backs, group: Sockets, color: "#0b0b0d", stl: nezha/parts/nezha_brick/jack_dark.stl}
    - {id: gold, label: Contacts, group: Sockets, color: "#975d0a", stl: nezha/parts/nezha_brick/gold.stl}
    - {id: iic, label: IIC mark, group: Sockets, color: "#0629ad", stl: nezha/parts/nezha_brick/iic.stl}
    - {id: j, label: J mark, group: Sockets, color: "#c03202", stl: nezha/parts/nezha_brick/j.stl}
    - {id: m, label: M mark, group: Sockets, color: "#ad0a06", stl: nezha/parts/nezha_brick/m.stl}
    - {id: pcb, label: Board, note: "51.6 × 42 × 1.6", group: "micro:bit", color: "#202024", stl: nezha/parts/nezha_brick/pcb.stl}
    - {id: led, label: LEDs, group: "micro:bit", color: "#bcad8f", stl: nezha/parts/nezha_brick/led.stl}
    - {id: switch, label: Buttons, group: "micro:bit", color: "#202020", stl: nezha/parts/nezha_brick/switch.stl}
    - {id: dot, label: Button caps, group: "micro:bit", color: "#404045", stl: nezha/parts/nezha_brick/dot.stl}
    - {id: usb, label: USB, group: "micro:bit", color: "#7c828c", stl: nezha/parts/nezha_brick/usb.stl}
    - {id: button, label: Power button, group: "micro:bit", color: "#c40605", stl: nezha/parts/nezha_brick/button.stl}
downloads:
  - name: nezha_brick
    title: Nezha brick with micro:bit
    note: The whole brick in one file, for laying out a robot
    color: "#d7d5cb"
    stl: [nezha/parts/nezha_brick/grey.stl, nezha/parts/nezha_brick/white.stl, nezha/parts/nezha_brick/jack.stl, nezha/parts/nezha_brick/jack_dark.stl, nezha/parts/nezha_brick/gold.stl, nezha/parts/nezha_brick/pcb.stl, nezha/parts/nezha_brick/led.stl, nezha/parts/nezha_brick/switch.stl, nezha/parts/nezha_brick/dot.stl, nezha/parts/nezha_brick/usb.stl, nezha/parts/nezha_brick/button.stl]
  - name: nezha_brick_case
    title: Case only
    note: Just the case, which is what LEGO and printed parts pin to
    color: "#3a3b40"
    stl: [nezha/parts/nezha_brick/grey.stl, nezha/parts/nezha_brick/white.stl]
---

The motors plug into the M sockets, the sensors into J1 to J4, and I2C devices into IIC.
The holes in the bottom of the case are on the 8 mm LEGO grid, so it pins straight onto a
Technic plate.
