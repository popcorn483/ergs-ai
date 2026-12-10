exec(open('/home/claude/g2/defs/gcse-english-literature.py').read())
G = T
T = {
'Shakespeare': G['Drama: other set plays'] + [
 ('Blank verse', 'Unrhymed iambic pentameter.'),
 ('Iambic pentameter', 'A line of ten syllables in five unstressed–stressed pairs.'),
 ('Hamartia', 'The tragic flaw of the protagonist.'),
 ('Hubris', 'Excessive pride leading to downfall.'),
 ('Catharsis', 'The release of emotion felt by the audience at the end of a tragedy.'),
 ('Peripeteia', 'A sudden reversal of fortune.'),
 ('Anagnorisis', 'The moment of recognition or discovery by the protagonist.'),
 ('Pathos', 'Quality that evokes pity or sadness.'),
 ('Comic relief', 'A humorous scene that relieves tension in a serious work.'),
 ('Rhyming couplet', 'Two consecutive rhyming lines, often ending a scene.'),
],
'Poetry pre-1900': G['Poetry anthology'] + [
 ('Romanticism', 'Late 18th–19th-century movement emphasising emotion, nature and the individual.'),
 ('Elegy', 'A poem mourning the dead.'),
 ('Ode', 'A lyric poem addressing a subject with praise.'),
 ('Ballad', 'A narrative poem, often in quatrains.'),
 ('Conceit', 'An extended, surprising comparison.'),
 ('Apostrophe', 'Addressing an absent person or abstract idea.'),
 ('Lyric', 'A short poem expressing personal feeling.'),
],
'The novel': G['Novel: other set novels'] + [
 ('Bildungsroman', 'A novel about a character\'s growth from youth to maturity.'),
 ('Gothic', 'A genre featuring mystery, horror and the supernatural.'),
 ('Unreliable narrator', 'A narrator whose account cannot be fully trusted.'),
 ('Free indirect discourse', 'Third-person narration that takes on a character\'s thoughts and voice.'),
 ('Stream of consciousness', 'Narrative presenting a character\'s continuous flow of thoughts.'),
 ('Epistolary novel', 'A novel written as letters or documents.'),
 ('Realism', 'Representation of everyday life as it is.'),
],
'Drama': [
 ('Naturalism', 'Theatre presenting life realistically.'),
 ('Expressionism', 'A style distorting reality to express inner emotion.'),
 ('Theatre of the Absurd', 'Drama presenting the meaninglessness of human existence.'),
 ('Kitchen sink drama', '1950s–60s British drama about working-class domestic life.'),
],
'Unseen poetry and prose': [],
}
