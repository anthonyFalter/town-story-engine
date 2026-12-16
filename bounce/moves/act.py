"""ACTING move family: pose-to-pose gestures, reactions, loops and weight.

    pose(a, t, name_or_dict)     snap to a named pose (2-fr travel, the spring lands it)
    point(a, t, at_xy, angry)    whip an arm at a world point; angry = sustained wobble
    wave(a, t)                   hi-wave
    shock(a, t)                  face swap, sink + arms down/out, hands to head, body bounce
    slap(a, t, side)             wind-up, 150 deg strike in 1.5 fr, held follow-through  (slap_contact(t) = hit time)
    weight(a, t) / lift(a, t)    0.06-0.1 stud dip on a load change; lift into a carry / sag out of it
    loop(a, t0, t1, kind)        scrub | headscrub | swat | tantrum (trapezoid waves, not sines)
    nod(a, t) / look(a, t, ...)  head acting

Timing source: STYLE.md (sections 2, 3), analysis/motion_6Bl1NGISmJQ_b.md (Mom arm switches f166-204, Kid shock
f372-381), motion_0IlYrGYWQTM.md (scrub loops, flinch, push loop), motion_wQiOezOSMAM_a.md / _b.md (slap f9-f28,
hit reaction, tantrum, turn-and-point f180-197). Frame counts are 30 fps reference frames (fr).

How it is built
- Keys are TARGETS; the actor's default springs (arms 5 fr / zeta 0.45, head 5 fr / 0.4, torso 5 fr / 0.5) make
  the overshoot and the settle. Measured on the bake: a 2-fr key gives visible travel ~2 fr, +15-17 % overshoot
  1 fr after arrival, -3 % undershoot, still 4-5 fr after the peak = Mom's arm switch (STYLE 2).
- Arm/head lags (+1 fr) come from the engine (a.lag). Pose-to-pose order: face (t) -> torso (t+1 fr) ->
  arms/head (+1 fr, engine) -> second, rising arm (+0.5 fr).
- Everything that must be exact (wobbles, loop waves, bounces) is KEYED, never a layer, so a later pose() simply
  takes over. No function leaves keys after the time it returns, except loop() which ends exactly at t1.
- Arm geometry (R6, straight arms): swing = elevation forward (0 down, 90 horizontal forward, 180 up),
  raise = sideways out, twist = azimuth of a forward arm: twist + = across the chest, - = out to the side
  (same sign for both arms). See ARM_AIM. Joint order = Roblox CFrame.Angles(raise, twist, swing) in the
  shoulder frame (anim.JOINT_ORDER): swing first, then twist about the vertical (= the arm's own long axis on
  a hanging or raised arm), then raise about the body's forward axis through the shoulder pivot.
- ARMS ABOVE THE SHOULDER: the R6 shoulder pivot is the arm's INNER edge (torso side, 0.5 below the top), so a
  pure sideways raise past ~100 deg swings the arm's root up over the torso top / behind the head (detached
  look). Roblox raises arms high by SWING (the jump pose is shoulder swing 180) and tilts them out with raise:
  use overhead(out, fwd) -> swing 180 - fwd, raise -out. Same hand direction as the old (swing fwd,
  raise 180 - out), but the arm's inner face stays against the torso side and its inner top corner tucks into
  the torso's top corner (Roblox Studio wave). Above the shoulder, raise MORE NEGATIVE = further out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import anim  # noqa: E402

F = 1 / 30.0  # one reference frame

P = dict(
    # ---- pose-to-pose (Mom f178.5-187.5: 2 fr travel, 15 % overshoot +0.5-1 fr, -5 % undershoot, still +3.5 fr)
    travel_fr=2.0,
    leg_comp=1.0,            # legs swing with torso.pitch so the feet stay planted (R6 torso = root)
    face_lead_fr=1.0,        # face swap this long before the body keys
    arm2_lag_fr=0.5,         # the rising arm starts this much after the dropping arm
    switch_dip=0.09,         # root.z key depth on an arm switch -> ~0.06 stud visible dip (Mom 0.06)
    dip_down_fr=1.0, dip_up_fr=2.0,
    dip_delay_fr=0.5,        # dip keys start 0.5 fr after the torso keys: bottom ~1 fr after the arms start (6B f179.5)
    gravity_k=0.25,          # arm ending hanging down: 2 fr to 25 % short of the target, then 3 fr ease "out"
    gravity_tail_fr=3.0,     #   -> 3 fr visible travel, ~4 % overshoot (6B bag drop 3 %)
    # ---- point (wQ f184-197): 1.5 fr whip, +20-35 % overshoot peaking ~2.5 fr after arrival, slow sink 6 fr
    point_fr=1.5,
    point_over=0.15,         # keyed overshoot past the target (fraction of the move); spring adds the rest
    point_hold_fr=1.0,       # the keyed overshoot is held this long
    point_sink_fr=5.0,
    point_elev=6.0,          # final elevation above horizontal
    point_head_lag_fr=1.5,   # head/torso follow the arm (gesture: the arm drives)
    angry_amp=9.5,           # keyed wobble amplitude (deg) -> ~+-10 deg after the spring
    angry_period_fr=10.5,
    angry_decay=0.97,        # per half cycle (zeta ~0.05: "almost no damping")
    # ---- wave
    # Roblox R6 wave: arm up by swing (180 - wave_fwd), tilted out wave_out from vertical, rocked +-wave_amp
    # about the body's forward axis at the shoulder (raise), slight turn about its own axis (twist)
    wave_period_fr=8.0, wave_amp=15.0, wave_out=25.0, wave_fwd=18.0, wave_twist=6.0,
    # ---- shock (Kid f372-381)
    shock_sink=-0.28,        # key; visible ~-0.22
    shock_antic_fr=1.5,
    shock_up_fr=2.5,
    shock_arm_lead_fr=2.0,   # arm keys start this long before the face swap (spring + arm lag ~1.5-2 fr)
    # ---- slap (CAMO f9.5-f28)
    slap_wind_fr=1.5, slap_hold_fr=1.5, slap_fr=1.0,
    slap_back=-150.0,        # arm azimuth at wind-up (deg, - = behind the side)
    slap_end=28.0,           # keyed end azimuth (follow-through, held); the spring carries it ~+40
    slap_contact_fr=3.2,     # strike start -> visible contact (arm crosses the front)
    slap_rise=0.06,          # root.z key above rest as the body pulls up (spring -> ~+0.07 peak)
    slap_crouch=-0.4,
    slap_elev=104.0,         # arm elevation during the strike (hand at the victim's head height)
    slap_lunge=26.0,         # torso pitch into the hit
    slap_slide=0.5,          # root slides this far toward the victim on the strike (studs)
    slap_follow_fr=12.0,
    # ---- weight (Mom: 0.06 stud per switch; lift up 2 fr, sag 6-7 fr)
    weight_dip=0.12, lift_fr=2.0, sag_fr=6.5,
    # ---- loops
    scrub_period_fr=8.0, swat_period_fr=5.0, tantrum_period_fr=11.0,
    loop_travel_fr=2.0,
    # ---- nod (Dad f223-232: 2 fr down 12 deg, hold 3, 3 up, +25 % above start)
    nod_deg=12.0, nod_down_fr=2.0, nod_hold_fr=3.0, nod_up_fr=3.0,
)

UPPER = ["larm.swing", "larm.raise", "larm.twist", "rarm.swing", "rarm.raise", "rarm.twist",
         "torso.pitch", "torso.roll", "torso.twist", "head.nod", "head.turn", "head.tilt"]

# Named poses. Values are (left, right) for "arms.*". A named pose is a FULL upper body: channels it does not list
# go back to 0. Measured/eyeballed from the references noted.
POSES = {
    "neutral": {},
    "rest": {"arms.raise": (4, 4)},
    # wQ f185-197: arm straight out at the side-front, ~5 deg above horizontal; head tilted, angry lean
    "point": {"rarm.swing": 96, "rarm.twist": -40, "torso.twist": -6, "torso.roll": 4, "head.tilt": 8,
              "head.turn": -10},
    # tantrum V / "ta-da" (wQ f84, 6B kid hop): arms 120-150 deg in a V
    "both_arms_up": {"arms.swing": (168, 168), "arms.raise": (-45, -45), "torso.pitch": -5, "head.nod": -10},
    # Kid shock f378: arms nearly vertical beside the head, hands at the crown (overhead, tilted 10 deg in)
    "hands_on_head": {"arms.swing": (175, 175), "arms.raise": (10, 10), "head.nod": -4},
    # wQ f17-f28 / f69-f71: hands pressed to the face, head bowed, shoulders hunched
    "hands_on_face": {"arms.swing": (140, 140), "arms.twist": (34, 34), "head.nod": 22, "torso.pitch": 12},
    "shrug": {"arms.raise": (43.6, 43.6), "arms.swing": (-1.3, -1.3), "arms.twist": (-26.9, -26.9), "head.tilt": 14,
              "head.nod": -4},
    "arms_crossed": {"arms.swing": (72, 80), "arms.twist": (62, 58), "head.tilt": -6, "head.nod": -5,
                     "torso.roll": -3},
    # 6B Mom/kid carry: arms locked forward at chest height
    "hold_forward": {"arms.swing": (80, 80), "arms.twist": (10, 10)},
    # 0Il f1-21 torso scrub (mid pose of the loop), f27-46 head scrub
    "scrub": {"arms.swing": (65, 85), "arms.twist": (40, 55), "head.nod": 4},
    "headscrub": {"arms.swing": (162.2, 162.2), "arms.twist": (27.7, 27.7), "arms.raise": (9, 9)},
    # 0Il f165 cover pose: arms folded high across the chest, head rolled
    "cover": {"arms.swing": (100, 92), "arms.twist": (60, 55), "head.tilt": 22, "head.nod": 10, "torso.pitch": 8},
    "hips": {"arms.raise": (26.2, 26.2), "arms.swing": (-5.3, -5.3), "arms.twist": (22.7, 22.7), "torso.roll": 4,
             "head.tilt": 6},
    "facepalm": {"rarm.swing": 142, "rarm.twist": 32, "head.nod": 20, "torso.pitch": 6},
    "think": {"rarm.swing": 118, "rarm.twist": 42, "head.tilt": 12, "head.turn": 8},
    # 6B Mom poses B / C (f184.5 / f194): one arm out horizontal, the other raised high; head toward the high arm
    "flex_r": {"rarm.raise": -42, "rarm.swing": 160, "larm.raise": 84, "larm.swing": 25, "head.tilt": 12,
               "head.turn": -10},
    "flex_l": {"larm.raise": -42, "larm.swing": 160, "rarm.raise": 84, "rarm.swing": 25, "head.tilt": -12,
               "head.turn": 10, "torso.twist": 25},
    "wave": {"rarm.raise": -25, "rarm.swing": 162, "head.tilt": 10},
}
POSES["ta-da"] = POSES["tada"] = POSES["both_arms_up"]
POSES["carry"] = POSES["hold_forward"]


# ------------------------------------------------------------------ helpers

def _full(name_or_dict):
    """Named pose -> full upper-body dict (unlisted channels 0). Dict -> expanded, partial."""
    if isinstance(name_or_dict, str):
        out = {c: 0.0 for c in UPPER}
        out.update(anim._expand(POSES[name_or_dict]))
        return out
    return anim._expand(name_or_dict)


def overhead(out, fwd=12.0):
    """(swing, raise) for an arm held above the shoulder the Roblox way: up by swing, tilted `out` deg out from
    vertical (negative = in toward the head), leaning `fwd` deg forward. Same hand direction as the old
    (swing fwd, raise 180 - out) but the arm stays against the torso side instead of hinging over its top."""
    return 180.0 - fwd, -out


def _elev(sw, ra):
    """Approximate hand height (-1 down .. +1 up) of an arm from swing/raise (twist only turns it)."""
    return -math.cos(math.radians(sw)) * math.cos(math.radians(ra))


def _legs_comp(body):
    """R6: the torso is the root, so torso.pitch tilts the legs too. Swing both legs by the same angle so the
    feet stay planted and the pitch reads as a bow at the hips (only if the pose does not key the legs)."""
    if "torso.pitch" in body and not any(c.startswith(("lleg", "rleg")) for c in body):
        body["lleg.swing"] = body["rleg.swing"] = body["torso.pitch"] * P["leg_comp"]
    return body


def _key(a, t, dur, pose, ease="smooth"):
    if pose:
        a.move(t, dur, pose, ease=ease)


def _local_angle(a, t, xy):
    """Azimuth of world point xy from the actor at time t: 0 = straight ahead, + = to the actor's right."""
    x, y = a.value("root.x", t), a.value("root.y", t)
    yaw = math.radians(a.value("root.yaw", t))
    fx, fy = -math.sin(yaw), math.cos(yaw)
    rx, ry = math.cos(yaw), math.sin(yaw)
    dx, dy = xy[0] - x, xy[1] - y
    return math.degrees(math.atan2(dx * rx + dy * ry, dx * fx + dy * fy))


def weight(a, t, depth=None, scene=None):
    """Weight dip on a load change: root.z down 1 fr, back up over 2 fr (keyed -0.12 -> ~0.06-0.08 stud visible
    after the root.z spring; bottom ~2 fr after t, still ~6 fr). Returns t + 3 fr."""
    d = P["weight_dip"] if depth is None else depth
    z0 = a.ch["root.z"].sample(t)
    a.move(t, P["dip_down_fr"] * F, {"root.z": z0 - d}, ease="out")
    a.move(t + P["dip_down_fr"] * F, P["dip_up_fr"] * F, {"root.z": z0}, ease="smooth")
    return t + (P["dip_down_fr"] + P["dip_up_fr"]) * F


# ------------------------------------------------------------------ pose to pose

def pose(a, t, name_or_dict, dur=None, face=None, dip=None, scene=None):
    """Snap to a pose. Timing (fr): face swap at t (if given), body keys from t+1; torso keys first, arms/head +1
    (engine lag), the arm that rises +0.5 more. Travel `dur` (default 2 fr) -> visible: 2 fr travel, +15 %
    overshoot ~1 fr after arrival, -3 % undershoot, still ~5 fr after the peak. An arm ending hanging down is a
    gravity stop (2 fr to 25 % short, then 3 fr ease-out: ~4 % overshoot, 6B f187.5-192). `dip`: weight dip (None = automatic when both arms swap
    up/down, Mom 0.06 stud). Returns the time the keys arrive (add 3-7 fr of hold before the next pose)."""
    dur = P["travel_fr"] * F if dur is None else dur
    if face:
        a.face(t, face)
        t = t + P["face_lead_fr"] * F
    tgt = _full(name_or_dict)
    # split per arm, decide who rises
    arms = {}
    for side in ("larm", "rarm"):
        ch = {c: v for c, v in tgt.items() if c.startswith(side)}
        if not ch:
            continue
        sw0, ra0 = a.ch[side + ".swing"].sample(t), a.ch[side + ".raise"].sample(t)
        sw1, ra1 = ch.get(side + ".swing", sw0), ch.get(side + ".raise", ra0)
        arms[side] = (ch, _elev(sw1, ra1) - _elev(sw0, ra0), _elev(sw1, ra1))
    opposite = len(arms) == 2 and arms["larm"][1] * arms["rarm"][1] < -0.04
    for side, (ch, de, e1) in arms.items():
        st = t + (P["arm2_lag_fr"] * F if opposite and de > 0 else 0.0)
        if e1 < -0.85 and de < -0.2:            # ends hanging straight down: gravity stop, no spring bounce
            k = P["gravity_k"]
            mid = {c: a.ch[c].sample(st) * k + v * (1 - k) for c, v in ch.items()}
            _key(a, st, dur, mid)
            _key(a, st + dur, P["gravity_tail_fr"] * F, ch, ease="out")
        else:
            _key(a, st, dur, ch)
    body = {c: v for c, v in tgt.items() if not c.startswith(("larm", "rarm"))}
    _legs_comp(body)
    _key(a, t, dur, body)
    if dip or (dip is None and opposite):
        weight(a, t + P["dip_delay_fr"] * F, P["switch_dip"] if dip in (None, True) else dip)
    return t + dur


# ------------------------------------------------------------------ gestures

def _drop(a, t, ch, dur=None):
    """Key channels `ch` to an arm-hanging-down target as a gravity stop: 2 fr to 25 % short, then 3 fr ease out
    -> visible 3 fr travel, ~4 % overshoot (6B bag drop f187.5-192: 3 %). Returns key end."""
    dur = P["travel_fr"] * F if dur is None else dur
    k = P["gravity_k"]
    mid = {c: a.ch[c].sample(t) * k + v * (1 - k) for c, v in ch.items()}
    a.move(t, dur, mid)
    a.move(t + dur, P["gravity_tail_fr"] * F, ch, ease="out")
    return t + dur + P["gravity_tail_fr"] * F


def point(a, t, at_xy=None, angry=False, side=None, hold=1.0, face=None, scene=None):
    """Whip an arm to point at world point at_xy (None = ahead-right). The arm drives: arm keys at t (visible
    ~t+1.5), torso/head follow +1.5 fr. Arm: 1.5-fr whip keyed 15 % past the target, held 1 fr, sinking back over
    5 fr ease-out -> visible: ~2 fr travel, peak ~+30 % ~1 fr after arrival, slow tail, no undershoot
    (wQ f184-191). angry=True (wQ f185-197): after the peak a keyed +-8 deg wobble, period 10.5 fr, decay 0.97
    per half (zeta ~0.05) -> ~+-10 deg sustained after the spring, until t+hold. Face 1 fr before (angry ->
    "angry"). Returns t + hold (the arm is still out; pose() something to lower it)."""
    ang = 25.0 if at_xy is None else _local_angle(a, t, at_xy)
    if side is None:
        side = "r" if ang >= -10 else "l"
    arm = side + "arm"
    out = ang if side == "r" else -ang                    # azimuth outward from the front
    out = max(-35.0, min(115.0, out))
    tw = -out
    sw1 = 90 + P["point_elev"]
    sw0 = a.ch[arm + ".swing"].sample(t)
    over = sw1 + P["point_over"] * (sw1 - sw0)
    if face or angry:
        a.face(t - F, face or "angry")
    tp = t + P["point_fr"] * F
    a.move(t, P["point_fr"] * F, {arm + ".swing": over, arm + ".twist": tw, arm + ".raise": 0}, ease="in")
    a.hold(tp + P["point_hold_fr"] * F, [arm + ".swing"])
    ts = tp + P["point_hold_fr"] * F
    t_end = t + hold
    if not angry:
        a.move(ts, P["point_sink_fr"] * F, {arm + ".swing": sw1}, ease="out")
    else:
        half = P["angry_period_fr"] * F / 2
        amp, sgn, tt = P["angry_amp"], -1, ts
        while tt + half < t_end - 1e-6:
            a.move(tt, half, {arm + ".swing": sw1 + sgn * amp}, ease="smooth")
            amp *= P["angry_decay"]
            tt += half
            sgn = -sgn
        a.move(tt, max(F, t_end - tt), {arm + ".swing": sw1}, ease="smooth")
    # the body follows the arm
    sgn_side = 1 if side == "r" else -1
    tb = t + P["point_head_lag_fr"] * F
    body = {"torso.twist": -0.18 * ang, "torso.roll": 4 * sgn_side, "head.turn": -0.3 * ang,
            "head.tilt": 14 * sgn_side}
    if angry:
        body.update({"torso.pitch": 8, "head.nod": 12})
    a.move(tb, 2 * F, _legs_comp(body))
    a.move(tb + 3 * F, 3 * F, {"head.tilt": 6 * sgn_side})   # the head tilt levels as the arm settles (f185-187)
    return t_end


def wave(a, t, side="r", n=2, face="happy", scene=None):
    """Hi-wave, Roblox R6 style (Studio reference: analysis/wave_right_roblox.png). Face at t; arm up from t+1
    (2 fr, sprung): overhead(wave_out, wave_fwd) = swing ~162 up the front, raise -25 = tilted out, so the arm's
    inner face stays on the torso side and its inner corner tucks into the torso's top corner. Then n
    side-to-side cycles (8 fr period: 2 fr travel + 2 fr hold) rocking the raise +-wave_amp about the body's
    forward axis at the shoulder, with a slight turn about the arm's own axis (twist +-wave_twist). Back to
    centre, then a gravity drop down the front (3 fr visible). Head tilts toward the arm +1 fr.
    Returns the key end of the drop."""
    arm = side + "arm"
    if face:
        a.face(t, face)
    t += F
    sw, ra = overhead(P["wave_out"], P["wave_fwd"])
    a.move(t, 2 * F, {arm + ".raise": ra, arm + ".swing": sw, arm + ".twist": 0})
    a.move(t + F, 3 * F, {"head.tilt": 10 if side == "r" else -10, "torso.roll": -3 if side == "r" else 3})
    tt = t + 4 * F
    half = P["wave_period_fr"] * F / 2
    for i in range(2 * n):
        sgn = -1 if i % 2 == 0 else 1          # -1: further out first, +1: in toward the head
        a.move(tt, P["loop_travel_fr"] * F, {arm + ".raise": ra + sgn * P["wave_amp"],
                                             arm + ".twist": -sgn * P["wave_twist"]}, ease="smooth")
        tt += half
    a.move(tt, 2 * F, {arm + ".raise": ra, arm + ".twist": 0})
    tt += 3 * F
    end = _drop(a, tt, {arm + ".raise": 4, arm + ".swing": 0, arm + ".twist": 0})
    a.move(tt + F, 3 * F, {"head.tilt": 0, "torso.roll": 0})
    return end


def shock(a, t, face="shock", scene=None):
    """Shock (Kid f372-381, face swap f373.5 = t): body keys start 1 fr BEFORE t (the spring delays them ~1 fr,
    so the visible sink starts at t). Visible: sink ~0.22 stud bottom ~t+1.5..2 with the arms swung down/out
    ~45 deg (the only real anticipation); hands up to the head t+1.5..4 (+10 %, top ~t+4.5); body rebound ~+0.03
    at t+3.5, dip ~0.15 at t+5.5, still ~t+7.5. Head dips with the body then faces front. Returns t + 8 fr."""
    a.face(t, face)
    z0 = a.ch["root.z"].sample(t)
    t0 = t - F
    ta = P["shock_antic_fr"] * F
    a.move(t0, ta, {"root.z": z0 + P["shock_sink"], "head.nod": 14, "torso.pitch": 6, "legs.swing": 6}, ease="out")
    tarm = t - P["shock_arm_lead_fr"] * F
    a.move(tarm, ta, {"arms.raise": (48, 48), "arms.swing": (14, 14), "arms.twist": (0, 0)}, ease="out")
    t1 = t0 + ta
    a.move(tarm + ta, P["shock_up_fr"] * F, _full("hands_on_head"))
    a.move(t1, 2 * F, {"root.z": z0 + 0.06, "torso.pitch": -3, "legs.swing": -3}, ease="smooth")
    a.move(t1 + 2 * F, 2 * F, {"root.z": z0 - 0.18}, ease="smooth")
    a.move(t1 + 4 * F, 2 * F, {"root.z": z0, "torso.pitch": 0, "legs.swing": 0}, ease="smooth")
    return t + 8 * F


def slap_contact(t):
    """Time (s) the slapping hand visibly crosses the front (hits the victim) for a slap() started at t."""
    return t + (P["slap_wind_fr"] + P["slap_hold_fr"] + P["slap_contact_fr"]) * F


def slap(a, t, side="r", victim_xy=None, scene=None):
    """Slap (CAMO f9.5-f28). Wind-up keys t..t+2.5 fr: arm flat at shoulder height ~135 deg behind the front, torso
    twisted 20 deg away, 0.4 crouch, head tucked (visible ~2.5 fr, extreme held ~1 fr). Strike: arm sweeps ~150
    deg in ~1.5-2 fr (key ease-in to +5, then 2.5 fr on to +28; the spring carries it ~+40 = follow-through and it
    is held there), torso lunges 30 deg + twists into it, root slides 0.5 toward victim_xy; body rises out of the
    crouch over 4 fr, the spring overshoots ~+16 %. Contact at slap_contact(t). Returns the end of the held
    follow-through (12 fr after the strike)."""
    s = 1 if side == "r" else -1
    arm = side + "arm"
    a.face(t - F, "angry")
    tw = P["slap_wind_fr"] * F
    z0 = a.ch["root.z"].sample(t)
    a.move(t, tw, {arm + ".swing": 92, arm + ".twist": P["slap_back"], arm + ".raise": 0}, ease="smooth")
    other = ("l" if side == "r" else "r") + "arm"
    a.move(t, tw, {other + ".swing": 47, other + ".raise": 21, other + ".twist": 19})
    a.move(t, tw, {"torso.twist": -20 * s, "torso.pitch": 10, "root.z": z0 + P["slap_crouch"], "head.nod": 18,
                   "head.turn": 10 * s, "lleg.swing": 22, "rleg.swing": -2, "legs.raise": (8, 8)}, ease="out")
    ts = t + tw + P["slap_hold_fr"] * F
    st = P["slap_fr"] * F
    a.move(ts, st, {arm + ".twist": 5, arm + ".swing": P["slap_elev"]}, ease="in")
    a.move(ts + st, 2.5 * F, {arm + ".twist": P["slap_end"]}, ease="out")
    a.move(ts, st, {other + ".swing": -20, other + ".raise": 15, other + ".twist": 0})
    lead, back = ("rleg", "lleg") if side == "r" else ("lleg", "rleg")
    a.move(ts, st, {"torso.twist": 22 * s, "torso.pitch": P["slap_lunge"], "head.nod": -5,
                    "head.turn": -8 * s, lead + ".swing": P["slap_lunge"] + 25,
                    back + ".swing": P["slap_lunge"] - 30}, ease="in")
    if victim_xy is not None:
        x0, y0 = a.ch["root.x"].sample(ts), a.ch["root.y"].sample(ts)
        dx, dy = victim_xy[0] - x0, victim_xy[1] - y0
        d = math.hypot(dx, dy) or 1.0
        k = P["slap_slide"] / d
        a.move(ts + F, 2 * F, {"root.x": x0 + dx * k, "root.y": y0 + dy * k}, ease="out")   # with the swing
    # lunge held 1 fr, then the body pulls up over 4 fr; root.z spring overshoots up (+16 %, CAMO f17.5)
    te = ts + st + F
    a.hold(te, ["torso.pitch"])
    a.move(te, 4 * F, {"root.z": z0 + P["slap_rise"], "torso.pitch": 3, lead + ".swing": 25,
                       back + ".swing": -25, "legs.raise": (4, 4)}, ease="smooth")
    a.move(te + 4 * F, 3 * F, {"root.z": z0, "torso.twist": 12 * s, "head.nod": 0, "head.turn": -15 * s},
           ease="smooth")
    return ts + st + P["slap_follow_fr"] * F


def lift(a, t, pose_name="hold_forward", up=True, scene=None):
    """Lift into a carry (up=True): arms snap up in 2 fr with a weight dip (~0.07 stud, 1 fr down / 2 up) and the
    head sinks 1 fr behind the torso (Mom f166-171). up=False: sag the load down slowly (6.5 fr, no overshoot)
    with the body rising a little. Returns the key arrival time."""
    if up:
        weight(a, t, P["weight_dip"])
        end = pose(a, t, pose_name, dur=P["lift_fr"] * F, dip=False)
        a.move(t + 2 * F, 1.5 * F, {"head.nod": 10})
        a.move(t + 3.5 * F, 3 * F, {"head.nod": 0})
        return end
    a.move(t, P["sag_fr"] * F, {"arms.swing": (0, 0), "arms.twist": (0, 0), "arms.raise": (0, 0)},
           ease="smooth")
    weight(a, t + P["sag_fr"] * F * 0.6, 0.06)
    return t + P["sag_fr"] * F


def nod(a, t, deg=None, quick=False, scene=None):
    """Head nod. Lazy (Dad f223-232): 2 fr down, 3 fr hold, 3 fr up, the head spring rises ~25 % above the
    start, still 2 fr later. quick=True: 1.5 down / 1 hold / 2 up. Returns key end."""
    d = P["nod_deg"] if deg is None else deg
    n0 = a.ch["head.nod"].sample(t)
    dn, hd, upf = (1.5, 1.0, 2.0) if quick else (P["nod_down_fr"], P["nod_hold_fr"], P["nod_up_fr"])
    a.move(t, dn * F, {"head.nod": n0 + d}, ease="smooth")
    a.move(t + (dn + hd) * F, upf * F, {"head.nod": n0}, ease="smooth")
    return t + (dn + hd + upf) * F


def look(a, t, turn=0.0, nod=0.0, tilt=None, dur=3 * F, body=0.25, scene=None):
    """Look: the head turns/nods to the target in `dur` (default 3 fr, head spring -> ~15 % overshoot, still ~5
    fr later), the torso twists `body` x the turn 1 fr later. Returns t + dur."""
    pose_ = {"head.turn": turn, "head.nod": nod}
    if tilt is not None:
        pose_["head.tilt"] = tilt
    a.move(t, dur, pose_)
    if body:
        a.move(t + F, dur, {"torso.twist": body * turn})
    return t + dur


# ------------------------------------------------------------------ loops

def _trap(p, segs, bounce):
    """Trapezoid wave value at p frames into the cycle. segs = [(level, travel_fr, hold_fr), ...] (one cycle).
    Travel = smoothstep from the previous level; the hold starts with a 1-fr bounce back by `bounce` x the step
    (reach the extreme, ease back 1 fr, come back: 0Il f19-21 279 -> 272 -> 277.5)."""
    L = sum(tr + h for _, tr, h in segs)
    p = p % L
    prev = segs[-1][0]
    for lvl, tr, h in segs:
        if p < tr:
            u = p / tr
            return prev + (lvl - prev) * (u * u * (3 - 2 * u))
        p -= tr
        if p < h:
            q = min(p, 2.0)
            return lvl - (lvl - prev) * bounce * math.sin(math.pi * q / 2.0)
        p -= h
        prev = lvl
    return segs[-1][0]


def _wave_layer(a, t0, t1, segs, chans, bounce=0.15, ramp_fr=2.0):
    """Add an (unsprung) trapezoid-wave layer between t0 and t1: chans = {channel: (amplitude, phase_fr)}.
    Amplitude ramps in/out over ramp_fr at the ends."""
    ramp = ramp_fr * F

    def fn(actor, t):
        if t <= t0 or t >= t1:
            return {}
        e = min(1.0, (t - t0) / ramp, (t1 - t) / ramp)
        e = e * e * (3 - 2 * e)
        out = {}
        for c, (amp, ph) in chans.items():
            out[c] = amp * e * _trap((t - t0) / F - ph, segs, bounce)
        return out
    a.layer(fn)


def loop(a, t0, t1, kind="scrub", scene=None):
    """Loops (0Il f1-46, f171-200; wQ f89-111). The base pose is keyed with pose() at t0 (sprung); the cycle is an
    exact, unsprung trapezoid-wave layer (STYLE 3 'Loops') from t0+2 fr to t1, so every extreme is a 2-3 fr
    hold with a 1-fr 15-20 % bounce, not a sine. Ends at t1 on the base pose (pose() to leave it).
    scrub      period 8 fr = 2 fr travel + 2 fr hold per half; arms in anti-phase across the chest
               (swing +-18, twist +-12 = ~45 deg shoulder p-p)
    headscrub  period 8 fr, arms over the head anti-phase (swing +-12, raise +-6), head roll +-2.5 deg 0.5 fr
               behind the left arm
    swat       period 5 fr square wave: 1 fr out, 1 fr held (2 up), 1 fr back, 2 fr held (3 down); back (right)
               arm swing 70 <-> 105 + raise +-10; front arm counter-tilts +-7 half a period later; head locked
    tantrum    period 11 fr (keyed, sprung): torso roll +-15, arms in a V pumping +-15 out of phase, legs kick
               at the roll extremes
    Returns t1."""
    if kind in ("scrub", "headscrub"):
        pose(a, t0, kind, dip=False)
        segs = [(1.0, 2.0, 2.0), (-1.0, 2.0, 2.0)]
        if kind == "scrub":
            ch = {"larm.swing": (18, 0), "rarm.swing": (-18, 0), "larm.twist": (12, 0), "rarm.twist": (-12, 0)}
        else:
            ch = {"larm.swing": (12, 0), "rarm.swing": (-12, 0), "larm.raise": (6, 0), "rarm.raise": (-6, 0),
                  "head.tilt": (-2.5, 0.5)}
        _wave_layer(a, t0 + 2 * F, t1, segs, ch, bounce=0.18)
        return t1
    if kind == "swat":
        base = {"rarm.swing": 66.6, "rarm.raise": 44.1, "rarm.twist": -22.5, "larm.swing": 78, "larm.twist": 60,
                "torso.roll": -6, "torso.twist": -12, "head.tilt": 10}
        pose(a, t0, base, dip=False)
        per = P["swat_period_fr"]
        segs = [(1.0, 1.0, 1.0), (-1.0, 1.0, 2.0)]
        ch = {"rarm.swing": (17.5, 0), "rarm.raise": (10, 0), "larm.swing": (7, per / 2)}
        _wave_layer(a, t0 + 2 * F, t1, segs, ch, bounce=0.1, ramp_fr=1.0)
        return t1
    if kind == "draw":                       # small circles with the right hand (drawing on someone / something)
        pose(a, t0, {"rarm.swing": 78, "rarm.raise": -10, "rarm.twist": 0, "head.nod": 10}, dip=False)
        segs = [(1.0, 1.5, 0.5), (-1.0, 1.5, 0.5)]
        ch = {"rarm.swing": (9, 0), "rarm.raise": (9, 1.0)}
        _wave_layer(a, t0 + 2 * F, t1, segs, ch, bounce=0.1, ramp_fr=1.0)
        return t1
    if kind == "tantrum":
        pose(a, t0, {"arms.raise": (-60, -60), "arms.swing": (170, 170), "arms.twist": (0, 0), "head.nod": -12},
             dip=False)
        half = P["tantrum_period_fr"] * F / 2
        tt, i = t0 + F, 0
        while tt + half <= t1 + 1e-6:
            s = 1 if i % 2 == 0 else -1
            a.move(tt, 2.5 * F, {"torso.roll": 15 * s, "head.tilt": -8 * s}, ease="smooth")
            a.move(tt + F, 2 * F, {"larm.raise": -60 - 15 * s, "rarm.raise": -60 + 15 * s}, ease="smooth")
            leg = "lleg" if s > 0 else "rleg"
            a.move(tt + 2 * F, 1.5 * F, {leg + ".swing": 35}, ease="out")
            a.move(tt + 3.5 * F, 2 * F, {leg + ".swing": 0}, ease="smooth")
            tt += half
            i += 1
        a.move(tt, 2 * F, {"torso.roll": 0, "head.tilt": 0})
        return t1
    raise ValueError(kind)


# ------------------------------------------------------------------ Moon Animator-style anime combat moves

def slash(a, t, lunge=1.4, heavy=False, scene=None):
    """Snappy Moon Animator sword slash: 3-fr coil wind-up -> 1.5-fr explosive diagonal strike + lunge -> hit-stop -> settle."""
    t_wind = max(0.0, t - 4.0 * F)
    z0 = a.value("root.z", t_wind)
    x0, y0 = a.value("root.x", t_wind), a.value("root.y", t_wind)
    yaw = math.radians(a.value("root.yaw", t_wind))
    fx, fy = -math.sin(yaw), math.cos(yaw)
    # 1. Coil anticipation
    a.move(t_wind, 2.5 * F, {
        "root.z": z0 - (0.35 if heavy else 0.24),
        "torso.twist": -40.0, "torso.pitch": -14.0, "torso.roll": -8.0,
        "rarm.swing": 168.0, "rarm.raise": -26.0, "rarm.twist": -25.0,
        "larm.swing": 72.0, "larm.raise": 12.0, "larm.twist": 36.0,
        "lleg.swing": -22.0, "rleg.swing": 24.0,
        "head.turn": 22.0, "head.nod": -8.0,
    }, ease="out")
    # 2. Explosive 1.5-frame snap strike + forward lunge
    a.move(t, 1.5 * F, {
        "root.x": x0 + fx * lunge, "root.y": y0 + fy * lunge,
        "root.z": z0 - 0.12,
        "torso.twist": 44.0, "torso.pitch": 26.0 if heavy else 18.0, "torso.roll": 10.0,
        "rarm.swing": 34.0, "rarm.raise": 14.0, "rarm.twist": 58.0,
        "larm.swing": -28.0, "larm.raise": 24.0, "larm.twist": -18.0,
        "lleg.swing": 34.0, "rleg.swing": -30.0,
        "head.turn": -18.0, "head.nod": 10.0,
    }, ease="out")
    if scene is not None:
        hx, hy = x0 + fx * (lunge + 1.2), y0 + fy * (lunge + 1.2)
        scene.effect(t + 1.5 * F, "impact", pos=(hx, hy, z0 + 2.8), radius=2.4 if heavy else 1.8, style="burst")
        scene.effect(t + 1.5 * F, "dust", pos=(x0 + fx * lunge, y0 + fy * lunge, z0), n=6, spread=1.8)
    # 3. Hit-stop hold (5 fr), then crisp settle into combat stance
    t_settle = t + 7.0 * F
    a.move(t_settle, 4.0 * F, {
        "root.z": z0,
        "torso.twist": 8.0, "torso.pitch": 6.0, "torso.roll": 0.0,
        "rarm.swing": 88.0, "rarm.raise": -4.0, "rarm.twist": 0.0,
        "larm.swing": 18.0, "larm.raise": 8.0, "larm.twist": 0.0,
        "lleg.swing": 8.0, "rleg.swing": -8.0,
        "head.turn": 0.0, "head.nod": 0.0,
    }, ease="smooth")
    return t_settle + 4.0 * F


def parry(a, t, scene=None):
    """Low wide anime guard/parry brace: weapon whips diagonally across chest with crisp recoil & impact burst."""
    t_prep = max(0.0, t - 2.0 * F)
    z0 = a.value("root.z", t_prep)
    x0, y0 = a.value("root.x", t_prep), a.value("root.y", t_prep)
    a.move(t_prep, 2.0 * F, {
        "root.z": z0 - 0.36,
        "torso.pitch": -16.0, "torso.twist": 26.0, "torso.roll": -8.0,
        "rarm.swing": 124.0, "rarm.raise": -10.0, "rarm.twist": 48.0,
        "larm.swing": 78.0, "larm.raise": 16.0, "larm.twist": 24.0,
        "lleg.swing": 28.0, "rleg.swing": -28.0,
        "head.turn": -12.0, "head.nod": 6.0,
    }, ease="out")
    if scene is not None:
        scene.effect(t, "impact", pos=(x0, y0 + 0.8, z0 + 3.0), radius=2.2, style="burst")
        scene.effect(t, "dust", pos=(x0, y0, z0), n=7, spread=2.2)
    # Sharp recoil dip on contact, then hold strong
    a.move(t + 1.5 * F, 2.5 * F, {
        "root.z": z0 - 0.48, "torso.pitch": -22.0,
    }, ease="out")
    a.move(t + 5.0 * F, 4.0 * F, {
        "root.z": z0 - 0.22, "torso.pitch": -8.0,
    }, ease="smooth")
    return t + 9.0 * F


def sky_charge(a, t, height=24.0, hold=2.0, fire_at=None, scene=None):
    """Exact unsprung sky-launch leap -> steady mid-air two-handed overhead sword charge -> violent downward beam-fire slash!
    Uses jump._zch(a) (exact unsprung vertical channel) so the character launches cleanly & NEVER wobbles/dances!"""
    import jump as J
    zch = J._zch(a)
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    # 1. Deep crouch anticipation on the ground (0.18s)
    t_crouch = t
    t_launch = t + 0.18
    t_apex = t_launch + 0.34
    t_fire = fire_at if fire_at is not None else (t_apex + hold)

    zch.key(0.0, 0.0, "linear")
    zch.key(t_crouch, 0.0, "linear")
    zch.key(t_launch, -0.45, "smooth")
    zch.key(t_apex, height, "out")
    # Rock-steady eerie slow float in the open sky (NO fast bobbing/dancing!)
    t_mid = (t_apex + t_fire) * 0.5
    zch.key(t_mid, height + 0.35, "smooth")
    zch.key(t_fire, height, "smooth")
    zch.key(t_fire + 0.16, height + 0.55, "out")  # crisp recoil lift on firing!
    zch.key(t_fire + 1.50, height + 0.40, "smooth")

    # Ground crouch pose
    a.move(t_crouch, 0.16, {
        "torso.pitch": 34.0, "torso.twist": 0.0,
        "rarm.swing": -25.0, "rarm.raise": 16.0, "larm.swing": -25.0, "larm.raise": 16.0,
        "lleg.swing": -30.0, "rleg.swing": 30.0, "head.nod": 12.0,
    }, ease="smooth")

    # Explosive launch shockwave on ground + mid-air rising pose
    if scene is not None:
        scene.effect(t_launch, "impact", pos=(x0, y0, 0.1), radius=3.8, style="ground")
        scene.effect(t_launch, "dust", pos=(x0, y0, 0.0), n=12, spread=3.8)
    a.move(t_launch, 0.28, {
        "torso.pitch": -18.0, "torso.twist": -8.0,
        "rarm.swing": 168.0, "rarm.raise": -10.0, "rarm.twist": 10.0,
        "larm.swing": 162.0, "larm.raise": 10.0, "larm.twist": -10.0,
        "lleg.swing": 36.0, "rleg.swing": -26.0,
        "head.nod": 20.0,
    }, ease="out")

    # 3. Tense charge wind-up pull-back right before firing
    t_pre = max(t_apex + 0.1, t_fire - 0.22)
    a.move(t_pre, 0.18, {
        "torso.pitch": -26.0, "torso.twist": -18.0,
        "rarm.swing": 176.0, "rarm.raise": -14.0, "larm.swing": 168.0, "larm.raise": 14.0,
    }, ease="smooth")

    # 4. VIOLENT DOWNWARD TWO-HANDED BEAM-FIRE SLASH! (points Claymore straight down at Kai!)
    a.move(t_fire, 0.12, {
        "torso.pitch": 38.0, "torso.twist": 14.0,
        "rarm.swing": 62.0, "rarm.raise": -4.0, "rarm.twist": 18.0,
        "larm.swing": 54.0, "larm.raise": 12.0, "larm.twist": -12.0,
        "lleg.swing": -18.0, "rleg.swing": 28.0,
        "head.nod": 26.0,
    }, ease="out")
    if scene is not None:
        scene.effect(t_fire + 0.10, "impact", pos=(x0, y0, height + 2.5), radius=3.5, style="burst")
    return t_fire + 0.35


def knockback(a, t, dx=-6.0, dy=-4.0, height=4.0, dur=0.75, scene=None):
    """Anime launch trajectory: blasts character flying backward through the air & slamming into the ground."""
    x0, y0, z0 = a.value("root.x", t), a.value("root.y", t), a.value("root.z", t)
    half = dur * 0.5
    # Launch upward & backward
    a.move(t, half, {
        "root.x": x0 + dx * 0.55, "root.y": y0 + dy * 0.55, "root.z": z0 + height,
        "torso.pitch": -68.0, "torso.roll": 18.0,
        "rarm.swing": 145.0, "rarm.raise": -35.0, "larm.swing": 135.0, "larm.raise": -35.0,
        "lleg.swing": 45.0, "rleg.swing": 25.0, "head.nod": -20.0,
    }, ease="out")
    # Slam down onto the ground
    a.move(t + half, half, {
        "root.x": x0 + dx, "root.y": y0 + dy, "root.z": z0 - 1.6,
        "torso.pitch": -88.0, "torso.roll": 0.0,
        "rarm.swing": 95.0, "rarm.raise": -55.0, "larm.swing": 85.0, "larm.raise": -50.0,
        "lleg.swing": 10.0, "rleg.swing": -10.0,
    }, ease="in")
    if scene is not None:
        scene.effect(t + dur, "dust", pos=(x0 + dx, y0 + dy, z0), n=12, spread=3.5)
        scene.effect(t + dur, "impact", pos=(x0 + dx, y0 + dy, z0 + 0.1), radius=3.4, style="ground")
    return t + dur


def combo_clash(a, t, role="attacker", scene=None):
    """Non-stop 4-hit Moon Animator anime duel exchange (dash -> cross-slash -> mid-air clash -> slam recoil).
    Eliminates static standing frames during battles!"""
    import jump as J
    zch = J._zch(a)
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    yaw0 = a.value("root.yaw", t)
    rad = math.radians(yaw0)
    fx, fy = -math.sin(rad), math.cos(rad)
    atk = (role == "attacker")

    # Initialize exact vertical channel
    zch.key(0.0, 0.0, "linear")
    zch.key(t, 0.0, "linear")

    # --- HIT 1 (t+0.00 -> t+0.45): Explosive dash lunge & initial clash ---
    x1, y1 = x0 + fx * (2.2 if atk else 1.8), y0 + fy * (2.2 if atk else 1.8)
    a.move(t, 0.16, {
        "root.x": x1, "root.y": y1,
        "torso.twist": -42.0 if atk else 30.0, "torso.pitch": -10.0 if atk else -16.0,
        "rarm.swing": 168.0 if atk else 128.0, "rarm.raise": -24.0 if atk else -10.0, "rarm.twist": -20.0 if atk else 48.0,
        "larm.swing": 70.0, "lleg.swing": 28.0, "rleg.swing": -28.0,
    }, ease="out")
    a.move(t + 0.18, 0.08, {
        "torso.twist": 46.0 if atk else -28.0, "torso.pitch": 26.0 if atk else -18.0,
        "rarm.swing": 36.0 if atk else 118.0, "rarm.raise": 16.0 if atk else -12.0, "rarm.twist": 58.0 if atk else 44.0,
        "larm.swing": -30.0, "lleg.swing": -26.0, "rleg.swing": 32.0,
    }, ease="out")
    if scene is not None:
        scene.effect(t + 0.24, "impact", pos=(x1 + fx * 1.1, y1 + fy * 1.1, 3.0), radius=2.4, style="burst")
        scene.effect(t + 0.24, "dust", pos=(x1, y1, 0.0), n=7, spread=2.2)

    # --- HIT 2 (t+0.55 -> t+1.05): Instant reverse backhand slash + recoil hop ---
    t2 = t + 0.55
    zch.key(t2, 0.0, "smooth")
    zch.key(t2 + 0.14, 1.3, "out")
    zch.key(t2 + 0.34, 0.0, "in")
    x2, y2 = x1 + fx * (-0.7 if atk else 0.9), y1 + fy * (-0.7 if atk else 0.9)
    a.move(t2, 0.14, {
        "root.x": x2, "root.y": y2,
        "torso.twist": -52.0 if atk else 48.0, "torso.pitch": 18.0,
        "rarm.swing": 96.0, "rarm.raise": -38.0 if atk else 32.0, "rarm.twist": -45.0 if atk else 52.0,
        "larm.swing": 82.0, "lleg.swing": 34.0, "rleg.swing": -34.0,
    }, ease="out")
    a.move(t2 + 0.16, 0.10, {
        "torso.twist": 50.0 if atk else -44.0, "torso.pitch": 24.0,
        "rarm.swing": 48.0, "rarm.raise": 28.0 if atk else -22.0, "rarm.twist": 60.0 if atk else -40.0,
    }, ease="out")
    if scene is not None:
        scene.effect(t2 + 0.22, "impact", pos=(x2 + fx * 1.0, y2 + fy * 1.0, 3.4), radius=2.2, style="burst")

    # --- HIT 3 (t+1.10 -> t+1.85): HIGH AERIAL MID-AIR BLADE CLASH! ---
    t3 = t + 1.10
    zch.key(t3, -0.30, "smooth")
    zch.key(t3 + 0.26, 3.8, "out")
    zch.key(t3 + 0.44, 3.5, "smooth")
    zch.key(t3 + 0.72, 0.0, "in")
    x3, y3 = x2 + fx * (0.9 if atk else -0.4), y2 + fy * (0.9 if atk else -0.4)
    a.move(t3, 0.24, {
        "root.x": x3, "root.y": y3,
        "torso.pitch": -20.0, "torso.twist": -36.0 if atk else 36.0,
        "rarm.swing": 172.0, "rarm.raise": -18.0, "larm.swing": 145.0,
        "lleg.swing": 42.0, "rleg.swing": -28.0,
    }, ease="out")
    a.move(t3 + 0.28, 0.10, {
        "torso.pitch": 34.0, "torso.twist": 44.0 if atk else -34.0,
        "rarm.swing": 40.0 if atk else 122.0, "rarm.raise": 14.0, "rarm.twist": 55.0,
        "larm.swing": -24.0, "lleg.swing": -26.0, "rleg.swing": 36.0,
    }, ease="out")
    if scene is not None:
        scene.effect(t3 + 0.36, "impact", pos=(x3 + fx * 1.0, y3 + fy * 1.0, 6.2), radius=2.8, style="burst")

    # --- HIT 4 (t+1.85 -> t+2.45): Ground slam landing + explosive recoil slide-back ---
    t4 = t + 1.85
    x4, y4 = x3 - fx * 1.4, y3 - fy * 1.4
    if scene is not None:
        scene.effect(t4, "impact", pos=(x3, y3, 0.1), radius=3.0, style="ground")
        scene.effect(t4, "dust", pos=(x3, y3, 0.0), n=10, spread=3.0)
    a.move(t4, 0.32, {
        "root.x": x4, "root.y": y4,
        "torso.pitch": -14.0 if not atk else 18.0, "torso.twist": 16.0 if not atk else -18.0,
        "rarm.swing": 96.0, "rarm.raise": -10.0, "rarm.twist": 12.0,
        "larm.swing": 48.0, "lleg.swing": 24.0, "rleg.swing": -24.0,
    }, ease="out")
    return t4 + 0.45


def combo_flurry(a, t, style="katana", scene=None):
    """Continuous 3-stage anime weapon showcase (NO freezing between hits!).
    Styles: 'katana' (flash-step zig-zag multi-slash), 'axe' (360-spin aerial slam), 'claymore' (3-hit heavy cleave)."""
    import jump as J
    zch = J._zch(a)
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    yaw0 = a.value("root.yaw", t)
    rad = math.radians(yaw0)
    fx, fy = -math.sin(rad), math.cos(rad)
    rx, ry = math.cos(rad), math.sin(rad)
    zch.key(0.0, 0.0, "linear")
    zch.key(t, 0.0, "linear")

    if style == "katana":
        # Flash-step 1 (dash right-forward + slash) -> Flash-step 2 (dash left-forward + reverse slash) -> low sheath crouch
        p1 = (x0 + fx * 1.8 + rx * 1.6, y0 + fy * 1.8 + ry * 1.6)
        p2 = (x0 + fx * 3.4 - rx * 1.2, y0 + fy * 3.4 - ry * 1.2)
        a.move(t, 0.18, {
            "root.x": p1[0], "root.y": p1[1], "torso.pitch": 28.0, "torso.twist": 48.0,
            "rarm.swing": 42.0, "rarm.raise": 22.0, "rarm.twist": 60.0, "lleg.swing": 36.0, "rleg.swing": -32.0,
        }, ease="out")
        if scene is not None:
            scene.effect(t + 0.16, "impact", pos=(p1[0], p1[1], 3.0), radius=2.4, style="burst")
            scene.effect(t + 0.16, "dust", pos=(p1[0], p1[1], 0.0), n=6, spread=2.0)
        a.move(t + 0.34, 0.18, {
            "root.x": p2[0], "root.y": p2[1], "torso.pitch": 24.0, "torso.twist": -52.0,
            "rarm.swing": 115.0, "rarm.raise": -32.0, "rarm.twist": -48.0, "lleg.swing": -34.0, "rleg.swing": 36.0,
        }, ease="out")
        if scene is not None:
            scene.effect(t + 0.50, "impact", pos=(p2[0], p2[1], 3.2), radius=2.6, style="burst")
            scene.effect(t + 0.50, "dust", pos=(p2[0], p2[1], 0.0), n=7, spread=2.2)
        a.move(t + 0.72, 0.25, {
            "torso.pitch": 12.0, "torso.twist": 14.0, "rarm.swing": 82.0, "rarm.raise": -8.0, "rarm.twist": 0.0,
            "lleg.swing": 16.0, "rleg.swing": -16.0,
        }, ease="smooth")
        return t + 1.05

    elif style == "axe":
        # Sprint -> 360-deg spinning aerial leap -> massive ground-shattering overhead axe slam!
        zch.key(t + 0.12, -0.35, "smooth")
        zch.key(t + 0.42, 4.6, "out")
        zch.key(t + 0.72, 0.0, "in")
        p1 = (x0 + fx * 2.8, y0 + fy * 2.8)
        a.move(t, 0.12, {"torso.pitch": 30.0, "rarm.swing": -30.0, "larm.swing": -30.0}, ease="smooth")
        a.move(t + 0.14, 0.46, {
            "root.x": p1[0], "root.y": p1[1], "root.yaw": yaw0 + 360.0,
            "torso.pitch": -18.0, "rarm.swing": 174.0, "rarm.raise": -14.0, "larm.swing": 162.0,
            "lleg.swing": 40.0, "rleg.swing": -30.0,
        }, ease="out")
        a.move(t + 0.62, 0.12, {
            "torso.pitch": 42.0, "torso.twist": 24.0,
            "rarm.swing": 28.0, "rarm.raise": 8.0, "larm.swing": 24.0,
            "lleg.swing": 34.0, "rleg.swing": -34.0,
        }, ease="out")
        if scene is not None:
            scene.effect(t + 0.72, "impact", pos=(p1[0] + fx * 1.2, p1[1] + fy * 1.2, 0.1), radius=4.2, style="ground")
            scene.effect(t + 0.72, "impact", pos=(p1[0] + fx * 1.2, p1[1] + fy * 1.2, 2.2), radius=2.8, style="burst")
            scene.effect(t + 0.72, "dust", pos=(p1[0] + fx * 1.2, p1[1] + fy * 1.2, 0.0), n=12, spread=3.8)
        a.move(t + 1.05, 0.25, {"torso.pitch": 10.0, "torso.twist": 0.0, "rarm.swing": 88.0, "larm.swing": 20.0}, ease="smooth")
        return t + 1.30

    else:  # claymore: heavy 3-hit cleave -> rising uppercut leap -> colossal overhead slam
        p1 = (x0 + fx * 1.5, y0 + fy * 1.5)
        p2 = (x0 + fx * 3.0, y0 + fy * 3.0)
        zch.key(t + 0.42, 0.0, "smooth")
        zch.key(t + 0.68, 2.8, "out")
        zch.key(t + 0.96, 0.0, "in")
        # Hit 1: wide cleave
        a.move(t, 0.16, {
            "root.x": p1[0], "root.y": p1[1], "torso.twist": 52.0, "torso.pitch": 22.0,
            "rarm.swing": 72.0, "rarm.raise": 28.0, "rarm.twist": 62.0,
        }, ease="out")
        if scene is not None:
            scene.effect(t + 0.16, "impact", pos=(p1[0] + fx * 1.2, p1[1] + fy * 1.2, 3.0), radius=2.5, style="burst")
        # Hit 2: rising uppercut leap
        a.move(t + 0.42, 0.22, {
            "root.x": p2[0], "root.y": p2[1], "torso.twist": -36.0, "torso.pitch": -22.0,
            "rarm.swing": 175.0, "rarm.raise": -18.0, "larm.swing": 155.0,
        }, ease="out")
        # Hit 3: colossal downward slam
        a.move(t + 0.84, 0.12, {
            "torso.twist": 34.0, "torso.pitch": 40.0,
            "rarm.swing": 26.0, "rarm.raise": 10.0, "rarm.twist": 50.0,
        }, ease="out")
        if scene is not None:
            scene.effect(t + 0.96, "impact", pos=(p2[0] + fx * 1.5, p2[1] + fy * 1.5, 0.1), radius=4.5, style="ground")
            scene.effect(t + 0.96, "dust", pos=(p2[0] + fx * 1.5, p2[1] + fy * 1.5, 0.0), n=12, spread=4.0)
        a.move(t + 1.25, 0.25, {"torso.pitch": 8.0, "torso.twist": 0.0, "rarm.swing": 88.0}, ease="smooth")
        return t + 1.50
