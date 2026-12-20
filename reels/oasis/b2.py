import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', 'Winners QF', [('HorakyRD', '2-0', 'Isaias', 'Winners QF'), ('Molina', '2-1', 'Lord Dimos02', 'Winners QF'),
                                     ('Lord Dimos02', '2-0', 'Nanovi', 'Losers R3'), ('10 Luka', '2-0', 'Papá Molina', 'Losers R3')]),
 ('SMASH ULTIMATE', 'Winners QF', [('HAPPY', '2-0', 'CPU-X', 'Winners QF'), ('Lycoris', '2-1', 'RoMaNcEJ', 'Winners R2'),
                                   ('Enma0', '2-0', 'Master of Videogames', 'Losers R3'), ('RayZenk', '2-0', 'Lamar', 'Losers R3')]),
 ('MARVEL TŌKON', 'Winners Semis', [('Shen-Long', '2-1', 'Star Platinum', 'Winners SF')]),
]
print(boletin(2, '12:25 P. M.', B, '/home/claude/oasis/oasis-boletin-2.jpg'))
