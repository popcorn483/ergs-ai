exec(open('/home/claude/g2/defs/gcse-home-economics-food-and-nutrition.py').read())
X = {
'Nutrients and diet': [
 ('Indispensable amino acids', 'Amino acids that cannot be made by the body and must come from the diet.'),
 ('Dispensable amino acids', 'Amino acids the body can make.'),
 ('Biological value', 'The proportion of absorbed protein that is used by the body.'),
 ('Glycaemic index', 'A ranking of carbohydrate foods by how quickly they raise blood glucose.'),
 ('Free sugars', 'Sugars added to food plus those naturally in honey, syrups and fruit juice.'),
 ('Estimated Average Requirement (EAR)|estimated average requirements', 'The average requirement of a group for energy or a nutrient.'),
 ('Reference Nutrient Intake (RNI)|RNI', 'The amount of a nutrient sufficient for 97.5% of a group.'),
 ('Lower Reference Nutrient Intake (LRNI)|LRNI', 'The amount of a nutrient sufficient for only 2.5% of a group.'),
 ('Bioavailability', 'The proportion of a nutrient that is absorbed and used by the body.'),
 ('Antioxidant', 'A substance that protects cells from damage by free radicals.'),
 ('Phytochemicals', 'Non-nutrient plant compounds that may benefit health.'),
],
'Diet across the lifespan': [
 ('Overweight', 'BMI of 25–29.9.'),
 ('Cardiovascular disease', 'Disease of the heart and blood vessels.'),
 ('Cancer', 'Uncontrolled division of abnormal cells that can spread.'),
 ('Cholesterol', 'A fatty substance made in the liver and carried in blood by lipoproteins.'),
 ('LDL cholesterol|LDL', 'Low-density lipoprotein, which carries cholesterol to cells and can be deposited in arteries.'),
 ('HDL cholesterol|HDL', 'High-density lipoprotein, which carries cholesterol back to the liver.'),
 ('Hypertension', 'High blood pressure.'),
],
'Food safety and hygiene': [
 ('Food security', 'Access by all people at all times to enough safe, nutritious food.'),
 ('Food fraud', 'Deliberately deceiving consumers about food for financial gain.'),
 ('Due diligence', 'Taking all reasonable steps to avoid committing an offence.'),
],
'Consumer awareness and food choice': [
 ('Functional food', 'Food with added health benefits beyond basic nutrition.'),
 ('Fortification', 'Adding nutrients to food.'),
],
}
for k, v in X.items(): T.setdefault(k, []).extend(v)
