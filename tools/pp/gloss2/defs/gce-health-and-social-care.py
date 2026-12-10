exec(open('/home/claude/g2/defs/gcse-health-and-social-care.py').read())
X = {
'Human growth and development': [
 ('Nature-nurture debate', 'Whether development is determined by genetics or environment.'),
 ('Attachment', 'A strong emotional bond between a child and carer.'),
 ('Cognitive development', 'Development of thinking and understanding.'),
],
'Health and well-being': [
 ('Dehydration', 'Excessive loss of body water.'),
 ('Holistic approach', 'Considering all aspects of a person\'s needs.'),
 ('Medical model', 'Approach seeing health as the absence of disease, treated by professionals.'),
 ('Social model', 'Approach seeing health as influenced by social and environmental factors.'),
],
'Care values and practice': [
 ('Discriminatory practice', 'Treating service users unfairly in care settings.'),
 ('Anti-discriminatory practice', 'Actively challenging discrimination in care.'),
 ('Institutional discrimination', 'Discrimination built into the policies and practices of an organisation.'),
 ('Whistle-blowing', 'Reporting wrongdoing within an organisation.'),
],
'Communication': [
 ('Tuckman\'s stages', 'Group formation stages: forming, storming, norming, performing.'),
 ('Argyle\'s communication cycle', 'A model of communication as a cycle: idea, message coded, sent, received, decoded, understood.'),
],
'Services and practitioners': [
 ('Tertiary care', 'Highly specialised care, e.g. specialist hospitals.'),
 ('Care plan', 'A document setting out how a person\'s needs will be met.'),
 ('Health and Social Care Trust', 'Body providing integrated health and social care in NI.'),
],
'Safeguarding and legislation': [
 ('Risk assessment', 'Identifying hazards and measures to reduce risk.'),
 ('Duty of care', 'The legal obligation to act in the interests of others.'),
],
}
for k, v in X.items(): T.setdefault(k, []).extend(v)
