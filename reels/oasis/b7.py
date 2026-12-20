import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', 'CAMPEÓN', [('Star Platinum', '3-2', 'Bryan-D', 'Gran Final')]),
 ('SMASH ULTIMATE', 'Losers Final', [('HAPPY', '3-0', 'Zapata', 'Winners Final'), ('PUNISHER', '3-2', 'EstebanGamer', 'Losers SF'),
                                     ('Zapata', 'VS', 'PUNISHER', 'EN JUEGO')]),
 ('MARVEL TŌKON', 'Losers', [('Star Platinum', '2-0', 'waifu', 'Losers QF'), ('HAPPY', '2-0', 'Larry Hatsu', 'Losers QF')]),
]
print(boletin(7, '2:40 P. M.', B, '/home/claude/oasis/oasis-boletin-7.jpg'))
