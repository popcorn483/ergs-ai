"""CCEA French / German / Spanish: re-sort past paper questions into the specification's sub-topics,
and mark GCSE Unit 2 (speaking) papers so the app hides them.
usage: python3 tools/pp/mfl_topics.py <papers/subject.json> <question-text.json from qtext.py>
Keeps every row and paper index (examiner comments, audio and glossary links stay valid)."""
import sys, json, re, unicodedata

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return ''.join(c for c in s if not unicodedata.combining(c)).replace('ß', 'ss')

GCSE = [
 ('C1', 'Myself, my family, relationships and choices', 'myself family relationship relationships friend friends parents brother sister marriage marry describe yourself personality character choices '
  'famille frere soeur parents ami amie amis mariage marier copain copine caractere personnalite relation entends '
  'familie bruder schwester eltern freund freundin freunde ehe heiraten verstehe charakter beziehung '
  'familia hermano hermana padres amigo amiga amigos boda casarse caracter personalidad llevo relacion novio novia'),
 ('C1', 'Social media and new technology', 'social media technology internet online mobile phone smartphone computer app apps website screen cyberbullying gaming video games '
  'reseaux sociaux technologie internet portable ordinateur ecran jeux video en ligne tablette '
  'soziale medien technologie handy computer bildschirm online internet tablet computerspiele '
  'redes sociales tecnologia movil ordenador pantalla internet en linea videojuegos tableta'),
 ('C1', 'Free time, leisure and daily routine', 'free time hobby hobbies pastimes leisure sport sports music film cinema reading routine daily breakfast get up weekend tv television '
  'temps libre passe-temps passetemps loisirs sport musique cinema lecture routine petit dejeuner leve week-end television escalade '
  'freizeit hobby hobbys sport musik kino lesen tagesablauf fruhstuck aufstehen wochenende fernsehen '
  'tiempo libre pasatiempos ocio deporte musica cine leer rutina desayuno levanto fin de semana television'),
 ('C1', 'Culture, customs, festivals and celebrations', 'festival festivals celebration celebrations customs culture christmas easter birthday tradition traditions food meal '
  'fete fetes noel paques anniversaire tradition coutume culture repas cuisine '
  'fest feste feier weihnachten ostern geburtstag tradition brauch kultur essen '
  'fiesta fiestas celebracion navidad semana santa cumpleanos tradicion costumbre cultura comida'),
 ('C2', 'My local area and the wider environment', 'local area town village region neighbourhood where you live environment pollution recycling recycle climate weather countryside city house home '
  'quartier ville village region environnement pollution recyclage recycler climat meteo campagne maison habite '
  'gegend stadt dorf region umwelt verschmutzung recycling klima wetter land haus wohne wohnort '
  'barrio ciudad pueblo region medio ambiente contaminacion reciclaje reciclar clima tiempo campo casa vivo'),
 ('C2', 'Community involvement', 'community volunteer volunteering charity help others fundraising '
  'communaute benevole benevolat association caritative aider '
  'gemeinschaft ehrenamtlich freiwillig wohltatigkeit helfen spenden '
  'comunidad voluntario voluntariado caridad ayudar solidario ong'),
 ('C2', 'Social and global issues', 'social issues global issues poverty homeless homelessness health healthy unhealthy diet smoking alcohol drugs racism discrimination unemployment war refugees '
  'pauvrete sans-abri sdf sante tabac alcool drogue racisme chomage guerre refugies '
  'armut obdachlos gesundheit gesund rauchen alkohol drogen rassismus arbeitslosigkeit krieg fluchtlinge '
  'pobreza sin techo salud sano fumar alcohol drogas racismo paro guerra refugiados'),
 ('C2', 'Travel and tourism', 'travel tourism holiday holidays trip tourist hotel campsite journey train plane abroad visit beach '
  'voyage vacances tourisme touriste hotel camping gare avion etranger plage visiter sejour '
  'reise urlaub ferien tourismus tourist hotel campingplatz bahnhof flug ausland strand besuchen '
  'viaje vacaciones turismo turista hotel camping estacion avion extranjero playa visitar'),
 ('C3', 'My studies and school life', 'school subject subjects teacher lesson lessons uniform timetable exam exams homework pupils class '
  'ecole college lycee matiere matieres prof professeur cours uniforme emploi du temps examen devoirs eleves classe '
  'schule fach facher lehrer lehrerin stunde uniform stundenplan prufung hausaufgaben schuler klasse '
  'colegio instituto asignatura asignaturas profesor clase uniforme horario examen deberes alumnos'),
 ('C3', 'Extra-curricular activities', 'extra-curricular clubs club after school activities trip school trip orchestra team '
  'activites extrascolaires club apres les cours echecs chorale '
  'ag arbeitsgemeinschaft nach der schule klub verein '
  'actividades extraescolares club despues de clase'),
 ('C3', 'Part-time jobs and money management', 'part-time job part time work experience pocket money money earn save spend babysitting '
  'petit boulot job argent de poche argent gagner economiser depenser stage mi-temps '
  'nebenjob teilzeitjob taschengeld geld verdienen sparen ausgeben praktikum '
  'trabajo a tiempo parcial paga dinero ganar ahorrar gastar practicas'),
 ('C3', 'Future plans and career', 'future plans career careers job ambition university study next year apprenticeship profession '
  'avenir projets carriere metier universite etudes apprentissage profession '
  'zukunft plane karriere beruf universitat studieren ausbildung '
  'futuro planes carrera profesion universidad estudiar aprendizaje'),
]
GCE = [
 ('ASR', 'Different family structures', 'family structure structures single-parent single parent blended stepfamily same-sex adoption famille monoparentale recomposee adoption familienstruktur alleinerziehend patchwork adoption familia monoparental reconstituida adopcion'),
 ('ASR', 'Roles and relationships within families', 'roles responsibilities household chores relationship parents role taches menageres responsabilites hausarbeit verantwortung rolle tareas domesticas responsabilidades papel'),
 ('ASR', 'Challenges for families', 'divorce separation conflict violence challenges divorce separation conflit scheidung trennung konflikt divorcio separacion conflicto'),
 ('ASR', 'Intergenerational issues', 'grandparents elderly generation generations intergenerational grands-parents personnes agees generation grosseltern senioren generation abuelos mayores generacion'),
 ('ASR', 'Influences on young people', 'peer pressure influence influences role model peers pression influence modele gruppenzwang einfluss vorbild presion de grupo influencia modelo'),
 ('ASC', 'Physical well-being', 'diet exercise healthy health obesity sport fitness alimentation regime sante obesite ernahrung gesundheit fettleibigkeit dieta salud obesidad ejercicio'),
 ('ASC', 'Risk-taking behaviour', 'smoking alcohol drugs binge extreme sports risk tabac alcool drogue risque sports extremes rauchen alkohol drogen risiko extremsport fumar alcohol drogas riesgo'),
 ('ASC', 'Dealing with stress and challenges', 'stress exams pressure anxiety mental health stress examens anxiete sante mentale stress prufungen angst psychische estres examenes ansiedad salud mental'),
 ('ASC', 'Hobbies and interests', 'hobbies interests sport music leisure loisirs musique passe-temps hobbys freizeit musik aficiones musica ocio'),
 ('ASC', 'The arts, film, fashion and design', 'art arts film cinema fashion design theatre mode cinema theatre kunst film mode theater arte cine moda teatro'),
 ('ASC', 'Social media and new technology', 'social media internet technology online smartphone reseaux sociaux technologie soziale medien technologie redes sociales tecnologia'),
 ('ASC', 'Holidays, festivals and tourism', 'holiday holidays festival tourism tourist travel vacances fete tourisme urlaub fest tourismus vacaciones fiesta turismo'),
 ('A2Y', 'Part-time jobs', 'part-time job petit boulot nebenjob trabajo a tiempo parcial'),
 ('A2Y', 'Education and employment', 'education employment unemployment school university education emploi chomage bildung arbeit arbeitslosigkeit educacion empleo paro'),
 ('A2Y', 'Career planning', 'career careers ambition aspirations carriere metier karriere beruf carrera profesion'),
 ('A2Y', 'Young people and democracy', 'vote voting democracy politics election elections vote democratie politique wahl demokratie politik voto democracia politica elecciones'),
 ('A2Y', 'European citizenship', 'europe european eu citizenship erasmus brexit europe europeen citoyennete europa europaisch staatsburgerschaft europa europeo ciudadania'),
 ('A2Y', 'Societal attitudes and young people', 'attitudes young people stereotypes society jeunes societe stereotypes jugendliche gesellschaft jovenes sociedad'),
 ('A2O', 'Equality and discrimination', 'equality inequality discrimination prejudice sexism racism egalite inegalite discrimination prejuges gleichberechtigung diskriminierung vorurteile igualdad desigualdad discriminacion prejuicios'),
 ('A2O', 'Poverty at home and abroad', 'poverty poor homeless hunger pauvrete pauvre sans-abri faim armut arm obdachlos hunger pobreza pobre hambre'),
 ('A2O', 'Immigration and emigration', 'immigration emigration immigrants migrants refugees immigration emigration immigres refugies einwanderung auswanderung fluchtlinge migranten inmigracion emigracion inmigrantes refugiados'),
 ('A2O', 'Multicultural society and identity', 'multicultural identity integration diversity multiculturel identite integration diversite multikulturell identitat integration vielfalt multicultural identidad integracion diversidad'),
 ('A2O', 'Conflict and its resolution', 'conflict war peace terrorism conflit guerre paix terrorisme konflikt krieg frieden terrorismus conflicto guerra paz terrorismo'),
 ('A2O', 'Sustainable living and the environment', 'environment climate pollution recycling sustainable energy environnement climat pollution recyclage durable umwelt klima verschmutzung nachhaltig medio ambiente clima contaminacion sostenible'),
 ('LANG', 'Use of language (grammar)', ''),
 ('SET', 'Extended writing: set film or literary text', ''),
]
HEAD = [  # an English (or target-language) heading at the top of the question decides the topic
 (0, 'myself|my family|family|relationships|friends|famille|familie|familia|mi familia|ma famille|meine familie|amis|freunde|amigos'),
 (1, 'social media|new technolog|technology|internet|reseaux sociaux|nouvelles technologies|soziale medien|technologie|redes sociales|tecnologia|mobile phones?|handy'),
 (2, 'free time|leisure|daily routine|pastimes|hobbies|sport|music|cinema|temps libre|loisirs|freizeit|tiempo libre|ocio|routine|tagesablauf|rutina'),
 (3, 'culture|customs|festivals?|celebrations?|christmas|food|fetes?|feste|fiestas?|navidad|weihnachten|noel'),
 (4, 'my local area|local area|environment|my town|where i live|weather|meteo|umwelt|medio ambiente|environnement|wetter|mon quartier|meine stadt|mi ciudad|mi barrio'),
 (5, 'community|volunteer|charity|benevolat|ehrenamt|voluntariado'),
 (6, 'social and global|global issues|social issues|stress|health|healthy living|homeless|poverty|sante|gesundheit|salud'),
 (7, 'travel|tourism|holidays?|tourisme|vacances|voyage|urlaub|ferien|reise|vacaciones|viaje|turismo'),
 (8, 'my studies|school life|school|studies|ecole|college|schule|colegio|instituto|vie scolaire|schulleben'),
 (9, 'extra-curricular|after-school|clubs?|activites extrascolaires|ags|actividades extraescolares'),
 (10, 'part-time jobs?|money management|pocket money|money|work experience|mi-temps|petits? boulots?|argent|nebenjobs?|taschengeld|geld|trabajo a tiempo parcial|dinero|paga'),
 (11, 'future plans|career|careers|future|jobs and careers|avenir|metiers?|stage professionnel|zukunft|berufe?|futuro|profesion'),
]
NAMES = {'C1': 'Identity, lifestyle and culture', 'C2': 'Local, national, international and global', 'C3': 'School life, studies and the world of work',
         'ASR': 'AS: Relationships', 'ASC': 'AS: Culture and lifestyle', 'A2Y': 'A2: Young people in society', 'A2O': 'A2: Our place in a changing world', 'LANG': 'Use of language', 'SET': 'Set film or text'}

def kw(spec):
    out = set(spec.split())
    # multi-word phrases inside the list
    for ph in re.findall(r"[a-z\-]+(?: [a-z\-]+){1,3}", spec): pass
    return out

def phrases(spec):
    return [p for p in re.split(r'\s{2,}', spec)]

def score(text, words, head):
    s = 0
    for w in words:
        if len(w) < 4: continue
        pat = r'\b' + re.escape(w) + (r'\w{0,3}\b' if len(w) > 5 else r'\b')
        s += len(re.findall(pat, text)) + 8 * len(re.findall(pat, head))
    return s

def main(jf, tf):
    D = json.load(open(jf)); T = json.load(open(tf))
    gce = jf.split('/')[-1].startswith('gce')
    TOP = GCE if gce else GCSE
    if not gce:
        for p in D['papers']:
            if str(p.get('u')) == '2': p['sp'] = 1
    Wds = [set(norm(t[2]).split()) for t in TOP]
    hits = [0] * len(TOP); un = 0
    for i, q in enumerate(D['qs']):
        p = D['papers'][q[0]]; txt = norm(T.get(str(i), ''))
        txt = re.sub(r'\b\d{5}\.\d{2}\b|\b[fhm]\d\b|examiner only|marks remark', ' ', txt)
        head = re.split(r'\b(read|listen|you |tick|answer|translate|lis |lies|lee |ecoute|hor |escucha|choose|write|complete)', re.sub(r'^[\s\d.]*(?:\([a-z]{1,3}\)\s*)*', '', txt))[0][:60]
        t1 = t2 = -1
        if gce and re.match(r'(AS3|A23)', str(p.get('u'))): t1 = len(TOP) - 1
        elif gce and re.search(r'use of language|section c\b|rewrite|correct form|fill (each|the) gap|complete (each|the) sentence', txt) and str(p.get('u')).startswith('AS2'): t1 = len(TOP) - 2
        elif not gce and (hm := [k for k, pat in HEAD if re.search(r'^(?:' + pat + r')\b', head.strip())]):
            t1 = hm[0]
        else:
            sc = sorted(((score(txt, Wds[k], head), k) for k in range(len(TOP)) if Wds[k]), reverse=True)
            if sc and sc[0][0] >= 2:
                t1 = sc[0][1]
                if len(sc) > 1 and sc[1][0] >= 3 and sc[1][0] >= 0.6 * sc[0][0]: t2 = sc[1][1]
        q[5], q[6] = t1, t2
        if t1 < 0: un += 1
        else: hits[t1] += 1
    D['paperUnitNames'] = {'AS2': 'Listening, reading and use of language', 'AS3': 'Extended writing', 'A22': 'Listening and reading', 'A23': 'Extended writing'} if gce else {'1': 'Listening', '3': 'Reading', '4': 'Writing'}
    D['topics'] = [[t[0], t[1]] for t in TOP]
    D['unitNames'] = {k: v for k, v in NAMES.items() if any(t[0] == k for t in TOP)}
    json.dump(D, open(jf, 'w'), separators=(',', ':'), ensure_ascii=False)
    print(jf.split('/')[-1], 'rows', len(D['qs']), 'unclassified', un, {TOP[k][1][:22]: h for k, h in enumerate(hits) if h})

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
