exec(open('/home/claude/g2/defs/gcse-technology-and-design.py').read())
X = {
'Materials and components': [
 ('Young\'s modulus', 'Stress ÷ strain; a measure of stiffness.'),
 ('Plasticity', 'Ability to be permanently deformed without breaking.'),
 ('Nanotechnology', 'Working with materials at the scale of 1–100 nm.'),
 ('Photodegradable plastic', 'A plastic that breaks down when exposed to light.'),
 ('Biodegradable plastic', 'A plastic broken down by microorganisms.'),
 ('Viscosity', 'A fluid\'s resistance to flow.'),
],
'Electronics and systems': [
 ('Integrated circuit (IC)|IC', 'A complete circuit on a single silicon chip.'),
 ('Pull-up resistor|pull up resistor', 'A resistor holding an input high until a switch pulls it low.'),
 ('Pull-down resistor', 'A resistor holding an input low until a switch pulls it high.'),
 ('Operational amplifier (op-amp)|op-amp', 'An integrated circuit amplifier with very high gain.'),
 ('Comparator', 'An op-amp circuit that compares two voltages.'),
 ('Monostable', 'A circuit with one stable state, giving a timed pulse.'),
 ('Astable', 'A circuit with no stable state, producing a continuous pulse.'),
 ('Flip-flop|bistable', 'A circuit with two stable states, used as memory.'),
 ('Boolean algebra', 'Algebra used to simplify logic expressions.'),
],
'Mechanical systems': [
 ('Torque', 'A turning force.'),
 ('Pneumatics', 'Systems using compressed air.'),
 ('Hydraulics', 'Systems using liquid under pressure.'),
],
'Design and manufacture': [
 ('Solid modelling', 'CAD modelling representing an object as a solid with mass properties.'),
 ('Product review', 'Evaluation of a product against its specification.'),
 ('Work order', 'A document specifying the manufacturing tasks to be done.'),
 ('Schedule', 'A plan showing the order and timing of production tasks.'),
 ('Incremental product', 'A product improved gradually from an existing product.'),
 ('Radical product', 'A completely new product that changes how something is done.'),
 ('Life-cycle assessment|life cycle assessment', 'Assessing the environmental impact of a product through its whole life.'),
 ('Environmental audit', 'A review of an organisation\'s impact on the environment.'),
 ('Cost-plus pricing', 'Adding a mark-up to the cost to set the price.'),
 ('Perceived value pricing', 'Setting the price based on what customers think the product is worth.'),
 ('Climate change', 'Long-term change in global climate caused mainly by human activity.'),
 ('Computer-integrated manufacture (CIM)|CIM', 'Manufacturing where computers control the whole process.'),
 ('Flexible manufacturing system', 'A production system that can easily switch between products.'),
],
}
for k, v in X.items(): T.setdefault(k, []).extend(v)
