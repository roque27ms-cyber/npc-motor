import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', 'Winners Final', [('Bryan-D', 'VS', 'Star Platinum', 'EN JUEGO'), ('Bryan-D', '3-2', 'HorakyRD', 'Winners SF'),
                                        ('Star Platinum', '3-1', 'Molina', 'Winners SF'), ('Lord Dimos02', '3-2', 'HorakyRD', 'Losers QF')]),
 ('SMASH ULTIMATE', 'Winners Semis', [('Zapata', '3-2', 'PUNISHER', 'Winners SF'), ('HAPPY', 'VS', 'EstebanGamer', 'EN JUEGO'),
                                      ('Sigil', '2-0', 'RoMaNcEJ', 'Losers R4')]),
 ('MARVEL TŌKON', 'Winners Semis', [('3000', '2-1', 'Larry Hatsu', 'Winners SF'), ('HAPPY', '2-0', 'Nanovi', 'Losers R3'),
                                    ('OneC31', '2-1', 'RoMaNcEJ', 'Losers R2')]),
]
print(boletin(4, '1:10 P. M.', B, '/home/claude/oasis/oasis-boletin-4.jpg'))
