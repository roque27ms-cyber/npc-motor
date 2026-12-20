import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', 'GRAN FINAL', [('Star Platinum', 'VS', 'Bryan-D', 'EN JUEGO'), ('Bryan-D', '3-0', 'Molina', 'Losers Final'),
                                     ('Molina', '3-2', 'Lord Dimos02', 'Losers SF')]),
 ('SMASH ULTIMATE', 'Losers Semis', [('PUNISHER', 'VS', 'EstebanGamer', 'EN JUEGO'), ('EstebanGamer', '3-1', 'Sigil', 'Losers QF'),
                                     ('PUNISHER', '3-1', 'Lycoris', 'Losers QF')]),
 ('MARVEL TŌKON', 'Losers', [('HAPPY', '2-0', 'Larry Hatsu', 'Losers QF'), ('Shen-Long', '2-0', '3000', 'Winners Final')]),
]
print(boletin(6, '2:10 P. M.', B, '/home/claude/oasis/oasis-boletin-6.jpg'))
