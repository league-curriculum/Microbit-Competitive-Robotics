---
title: Cutebot Pro chassis
slug: cutebot-pro-chassis
kind: part
category: Chassis
weight: 70
description: The Cutebot Pro without its micro:bit, for designing parts that fit it. Both decks, the motors, the wheels and the caster.
made: Bought (ELECFREAKS)
model:
  robot: cutebot/pro
  iso: [-1.0, 1.55, 1.05]
  except: [microbit, microbit_parts, microbit_pads]
downloads:
  - name: cutebot_pro_decks
    title: Decks
    note: Upper and lower deck with their holes, for laying out what pins on
    color: "#2a6bd1"
    iso: [-1.0, 1.55, 1.05]
    stl: [cutebot/stl/pro/upper_deck.stl, cutebot/stl/pro/lower_deck.stl, cutebot/stl/pro/standoffs.stl, cutebot/stl/pro/battery.stl]
  - name: cutebot_pro_drive
    title: Wheels and motors
    note: Tyres, hubs, motor housings and motors
    color: "#3a3d42"
    iso: [-1.0, 1.55, 1.05]
    stl: [cutebot/stl/pro/tyres.stl, cutebot/stl/pro/hubs.stl, cutebot/stl/pro/housings.stl, cutebot/stl/pro/motors.stl]
  - name: cutebot_pro_caster
    title: Caster
    color: "#7d858d"
    stl: [cutebot/stl/pro/caster.stl, cutebot/stl/pro/caster_ball.stl, cutebot/stl/pro/caster_hardware.stl]
license: "Some small components are KiCad 3D library models, CC BY-SA 4.0 with KiCad's exception."
---

Coordinates: +x is the robot's right, +y forward (the micro:bit end), and the origin is
on the ground under the axle. Every hole on both decks is on the 8 mm LEGO grid.

Approximate: the caster (about ±0.5 mm), the heights of the switch, IR receiver and
chips, and the motors, which are modelled as N20s.
