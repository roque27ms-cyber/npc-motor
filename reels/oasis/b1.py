import sys; sys.path.insert(0, '/home/claude/oasis')
from piezas import boletin
B = [
 ('STREET FIGHTER 6', '19 jugadores', [('Bryan-D', '2-0', '10 Luka', 'Winners QF'), ('HorakyRD', '2-0', 'OneC31', 'Winners R2'),
                                       ('Lord Dimos02', '2-0', '3000', 'Winners R2'), ('Sigalrd', '2-0', 'Papá Molina', 'Winners R2')]),
 ('SMASH ULTIMATE', '30 jugadores', [('PUNISHER', '2-0', 'Félix', 'Winners R2'), ('CPU-X', '2-1', 'Enma0', 'Winners R2'),
                                     ('Zapata', '2-0', 'yedro', 'Winners R2'), ('HAPPY', '2-0', 'Aeos', 'Winners R2')]),
 ('MARVEL TŌKON', '13 jugadores', [('Star Platinum', '2-0', 'HAPPY', 'Winners QF'), ('Shen-Long', '2-1', 'Nanovi', 'Winners QF')]),
]
print(boletin(1, '12:00 P. M.', B, '/home/claude/oasis/oasis-boletin-1.jpg'))
