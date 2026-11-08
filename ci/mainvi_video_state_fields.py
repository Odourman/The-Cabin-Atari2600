"""Authoritative RIOT RAM offsets for the MAIN VI natural-gameplay video monitor.
CPU $80..$FF -> Stella M6532 RAM offsets $00..$7F. Read only.
"""
FIELDS=[
 ("player_x",0x00),("player_y",0x02),("dead",0x0D),("tick",0x0E),
 ("attack_dir",0x0F),("swing",0x11),("swing_hit",0x13),
 ("axe_x",0x1D),("axe_y",0x1E),
 ("monster_x0",0x21),("monster_x1",0x22),
 ("monster_y0",0x23),("monster_y1",0x24),
 ("hp0",0x25),("hp1",0x26),
 ("door_timer0",0x29),("door_timer1",0x2A),
 ("door_open0",0x2B),("door_open1",0x2C),
 ("tip_col0",0x42),("tip_col1",0x43),
 ("tip_row0",0x44),("tip_row1",0x45),
 ("cut_cell0",0x4C),("cut_cell1",0x4D),
 ("captured",0x6C),("escape_count",0x6D),
 ("girl_block",0x71),("sec_bin",0x3D),
]
FIELDS += [("vine_map_%02d" % i, 0x4E+i) for i in range(30)]
NAMES=[name for name,_ in FIELDS]
