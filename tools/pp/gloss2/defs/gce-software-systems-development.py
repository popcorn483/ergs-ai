exec(open('/home/claude/g2/defs/gce-digital-technology.py').read())
D = T
T = {
'Programming': D['Programming and algorithms'] + [x for x in D['Systems development approaches'] if x[0].split('|')[0] in ('Object-oriented programming|OOP'.split('|')[0], 'Class', 'Object', 'Encapsulation', 'Inheritance', 'Polymorphism', 'Algorithm', 'Syntax')] + [
 ('Event-driven programming', 'Programming where the flow is determined by events such as clicks.'),
 ('Method', 'A subroutine belonging to a class.'),
 ('Constructor', 'A method that creates and initialises an object.'),
 ('Overloading', 'Several methods with the same name but different parameters.'),
 ('Overriding', 'A subclass redefining a method inherited from its parent.'),
 ('Abstract class', 'A class that cannot be instantiated, used as a base for other classes.'),
 ('Interface', 'A set of method declarations a class must implement.'),
],
'Systems development': [x for x in D['Systems development approaches'] if x[0].split('|')[0] not in ('Object-oriented programming', 'Class', 'Object', 'Encapsulation', 'Inheritance', 'Polymorphism', 'Algorithm', 'Syntax')] + D['Requirements, HCI and testing'] + [
 ('Gantt chart', 'A chart showing project tasks against time.'),
 ('PERT chart', 'A network diagram showing task dependencies and the critical path.'),
 ('Float', 'Time a task can be delayed without delaying the project.'),
 ('Critical path', 'The longest sequence of dependent tasks, giving the minimum project duration.'),
 ('UML', 'Unified Modelling Language: diagrams for designing object-oriented systems.'),
 ('Use case diagram', 'A UML diagram showing how users interact with a system.'),
 ('Class diagram', 'A UML diagram showing classes, attributes, methods and relationships.'),
],
'Data and databases': D['Databases (AS)'] + D['Databases and SQL'],
}
