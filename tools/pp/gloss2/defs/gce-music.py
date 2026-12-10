exec(open('/home/claude/g2/defs/gcse-music.py').read())
X = {
'Elements of music': [
 ('Appoggiatura', 'A dissonant note on the beat resolving by step.'),
 ('Suspension', 'A note held over from one chord to the next, creating a dissonance that resolves.'),
 ('Tierce de Picardie', 'A major chord ending a piece in a minor key.'),
 ('Neapolitan sixth', 'A major chord on the flattened second degree in first inversion.'),
 ('Augmented sixth', 'A chromatic chord containing an augmented sixth interval.'),
 ('Diminished seventh', 'A chord of stacked minor thirds.'),
 ('Chromatic', 'Using notes outside the key.'),
 ('Diatonic', 'Using notes within the key.'),
 ('Imitation', 'One part copying a phrase from another.'),
 ('Canon', 'Strict imitation of a melody throughout.'),
 ('Fugue', 'A contrapuntal piece based on a subject introduced in each voice.'),
 ('Sonata form', 'A structure with exposition, development and recapitulation.'),
 ('Through-composed', 'Music without repeated sections.'),
 ('Strophic', 'The same music repeated for each verse.'),
 ('Word painting', 'Music reflecting the meaning of the words.'),
 ('Melisma', 'Several notes sung to one syllable.'),
 ('Syllabic', 'One note per syllable.'),
 ('Hemiola', 'Rhythmic shift making three beats in two bars feel like two bars of three.'),
],
}
for k, v in X.items(): T.setdefault(k, []).extend(v)
