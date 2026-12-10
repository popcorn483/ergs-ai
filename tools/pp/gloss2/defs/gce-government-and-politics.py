exec(open('/home/claude/g2/defs/gcse-government-and-politics.py').read())
X = {
'Political systems and democracy': [
 ('Legitimacy', 'The rightful exercise of power, accepted by the people.'),
 ('Pluralism', 'Power is dispersed among many competing groups.'),
 ('Elitism', 'Power is held by a small elite.'),
 ('Liberal democracy', 'Democracy with free elections, rule of law and protected rights.'),
 ('Tyranny of the majority', 'When a majority uses its power to oppress minorities.'),
 ('Mandate', 'Authority to govern given by winning an election.'),
 ('Additional Member System', 'A mixed electoral system combining constituency seats and list seats.'),
],
'Parliament and government': [
 ('Parliamentary sovereignty', 'Parliament is the supreme law-making body and can make or unmake any law.'),
 ('Collective responsibility', 'All ministers must publicly support government decisions.'),
 ('Individual ministerial responsibility', 'Ministers are accountable for their departments.'),
 ('Prime ministerial government', 'The view that power is concentrated in the Prime Minister.'),
 ('Cabinet government', 'The view that decisions are made collectively by the Cabinet.'),
 ('Royal prerogative', 'Powers exercised by ministers in the name of the Crown.'),
 ('Scrutiny', 'Close examination of government actions.'),
],
'Northern Ireland politics': [
 ('Consociationalism', 'Power-sharing democracy for divided societies, with grand coalition, proportionality and mutual veto.'),
 ('Designation', 'MLAs registering as unionist, nationalist or other.'),
 ('St Andrews Agreement', '2006 agreement restoring devolution in NI.'),
],
'Parties and pressure groups': [
 ('Adversarial politics', 'Politics based on conflict between government and opposition.'),
 ('Consensus politics', 'Broad agreement between parties on key policies.'),
],
'Rights and the constitution': [
 ('Judicial review', 'The power of courts to review the lawfulness of government actions.'),
 ('Codified constitution', 'A constitution written in a single document.'),
 ('Entrenchment', 'Protection of constitutional rules by special procedures for change.'),
 ('Federalism', 'Division of power between central and regional governments.'),
],
'Comparative and international politics': [
 ('Executive order', 'A directive issued by the US President with the force of law.'),
 ('Executive agreement', 'An agreement with a foreign government made by the US President without Senate approval.'),
 ('Checks and balances', 'Each branch of government can limit the powers of the others.'),
 ('Pork-barrel politics', 'Legislators securing spending for their own districts to win votes.'),
 ('Filibuster', 'Prolonged speaking in the US Senate to delay a vote.'),
 ('Oireachtas', 'The Irish national parliament.'),
 ('Dáil Éireann|Dáil', 'The lower house of the Oireachtas.'),
 ('Taoiseach', 'The head of government of Ireland.'),
],
}
for k, v in X.items(): T.setdefault(k, []).extend(v)
