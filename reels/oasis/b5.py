import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', 'Gran Final a la vista', [('Star Platinum', '3-0', 'Bryan-D', 'Winners Final'), ('Molina', '3-2', 'Isaias', 'Losers QF'),
                                                ('Molina', 'VS', 'Lord Dimos02', 'EN JUEGO')]),
 ('SMASH ULTIMATE', 'Winners Final', [('HAPPY', '3-2', 'EstebanGamer', 'Winners SF'), ('Lycoris', '3-0', 'RayZenk', 'Losers'),
                                      ('Lycoris', '2-0', 'Larry Hatsu', 'Losers R4')]),
 ('MARVEL TŌKON', 'Gran Final a la vista', [('Shen-Long', '2-0', '3000', 'Winners Final'), ('waifu', '2-0', 'OneC31', 'Losers R3'),
                                            ('Larry Hatsu', 'VS', 'HAPPY', 'EN JUEGO')]),
]
print(boletin(5, '1:50 P. M.', B, '/home/claude/oasis/oasis-boletin-5.jpg'))
