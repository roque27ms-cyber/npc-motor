import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', 'Winners Semis', [('Bryan-D', 'VS', 'HorakyRD', 'EN JUEGO'), ('Star Platinum', '2-1', 'Sigalrd', 'Winners QF'),
                                        ('Isaias', '3-0', '10 Luka', 'Losers'), ('-RS-', '2-1', 'Sigalrd', 'Losers R3')]),
 ('SMASH ULTIMATE', 'Winners Semis', [('PUNISHER', 'VS', 'Zapata', 'EN JUEGO'), ('PUNISHER', '2-0', 'waifu', 'Winners QF'),
                                      ('EstebanGamer', '2-1', 'Lycoris', 'Winners QF'), ('Zapata', '2-0', 'Sigil', 'Winners QF')]),
 ('MARVEL TŌKON', 'Winners QF', [('Larry Hatsu', '2-1', 'OneC31', 'Winners QF'), ('HAPPY', '2-0', 'JL', 'Losers R2')]),
]
print(boletin(3, '12:45 P. M.', B, '/home/claude/oasis/oasis-boletin-3.jpg'))
