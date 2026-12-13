BUS = [
 ('E', 'Enterprise and entrepreneurs', r'enterpris|entrepreneur|risk.tak|innovat|invent|start.?up|idea'),
 ('E', 'Business aims, objectives and stakeholders', r'\baims?\b|objective|stakeholder|mission|SMART|survival|shareholder|profit maximis|social enterprise|corporate social|CSR'),
 ('E', 'Business ownership and legal structure', r'sole trader|partnership|limited (company|liability)|\bltd\b|\bplc\b|franchis|co.?operative|unlimited liability|incorporat|public sector|private sector|charit'),
 ('E', 'Business plans and location', r'business plan|location|site|premises|rent|footfall|near (to )?(customers|suppliers)'),
 ('M', 'Market research and segmentation', r'market research|primary research|secondary research|questionnaire|survey|focus group|segment|target market|sampl|market map|niche|mass market|demographic'),
 ('M', 'Product, branding and product life cycle', r'product life cycle|\bproduct\b|brand|packaging|boston|BCG|portfolio|USP|unique selling|extension strateg|new product|differentiat'),
 ('M', 'Pricing and place (distribution)', r'pric(e|ing)|penetration|skimming|psychological|competitive pricing|cost.plus|loss leader|elasticity|distribution|channel|wholesal|retail|e.?commerce|online sales|place'),
 ('M', 'Promotion and advertising', r'promot|advertis|social media|sponsor|public relations|\bPR\b|sales promotion|loyalty|influencer|marketing mix|4\s*Ps|7\s*Ps'),
 ('P', 'Recruitment and selection', r'recruit|selection|job (description|specification|advert|analysis)|person specification|interview|application form|CV|shortlist|internal recruitment|external recruitment|aptitude'),
 ('P', 'Training, appraisal and workforce planning', r'training|induction|on.the.job|off.the.job|appraisal|workforce planning|retention|labour turnover|absenteeism|redundan|dismiss'),
 ('P', 'Motivation and leadership', r'motivat|maslow|herzberg|taylor|mayo|mcgregor|leadership|autocratic|democratic|laissez|financial incentive|bonus|commission|piece rate|fringe benefit|job (enrichment|rotation|enlargement)|empower|teamwork'),
 ('P', 'Organisational structure and communication', r'organisation(al)? (structure|chart)|hierarch|span of control|chain of command|delegat|centralis|decentralis|flat|tall|matrix|communication|line manager'),
 ('P', 'Employment law and employee relations', r'employment law|minimum wage|discriminat|equal pay|contract of employment|health and safety|trade union|industrial action|collective bargaining|working time|ACAS|employee relations'),
 ('O', 'Production methods and efficiency', r'production|job production|batch|flow production|mass production|capacity|productivity|lean|just.in.time|\bJIT\b|kaizen|automation|robot|technology|economies of scale|outsourc'),
 ('O', 'Quality management', r'quality|TQM|total quality|quality (control|assurance)|ISO|benchmark|kitemark|customer satisfaction|defect'),
 ('O', 'Stock control and supply chain', r'stock|inventory|buffer|re.?order|lead time|supplier|supply chain|procurement|logistics'),
 ('O', 'Customer service', r'customer service|customer (care|satisfaction|loyalty|complaint)|after.sales'),
 ('F', 'Sources of finance', r'source(s)? of finance|loan|overdraft|share capital|venture capital|crowd.?fund|grant|retained profit|trade credit|leasing|hire purchase|debt factoring|personal savings|bank'),
 ('F', 'Costs, revenue, profit and break-even', r'break.?even|fixed cost|variable cost|total cost|revenue|contribution|margin of safety|\bprofit\b|loss'),
 ('F', 'Cash flow and budgeting', r'cash.?flow|budget|variance|opening balance|closing balance|inflow|outflow|liquidity'),
 ('F', 'Financial statements and ratio analysis', r'income statement|profit and loss|statement of financial position|balance sheet|ratio|gross profit margin|net profit margin|ROCE|current ratio|acid test|gearing|asset|liabilit|depreciation|working capital|accounts'),
 ('F', 'Investment appraisal and decision making', r'investment appraisal|payback|average rate of return|\bARR\b|net present value|\bNPV\b|discount|decision tree|expected value|SWOT|PEST|critical path|sensitivity|forecast'),
 ('X', 'Business growth, mergers and takeovers', r'growth|merger|takeover|acquisition|integration|horizontal|vertical|conglomerate|internal growth|organic growth|diseconomies'),
 ('X', 'External influences: economy, law and competition', r'interest rate|inflation|unemployment|exchange rate|recession|economic|legislation|consumer protection|competition|government|tax|PESTLE|political'),
 ('X', 'Globalisation, trade and the EU', r'globali|multinational|\bMNC\b|international trade|export|import|tariff|quota|\bEU\b|european union|emerging market|Brexit|protectionism'),
 ('X', 'Ethics, sustainability and change', r'ethic|environment|sustainab|green|change management|resistance to change|corporate culture|culture|fair ?trade|pressure group'),
]
BUS_UN = {'E': 'Enterprise and the business', 'M': 'Marketing', 'P': 'People', 'O': 'Operations', 'F': 'Finance', 'X': 'Growth and the external environment'}
S['gcse-business-studies'] = dict(T=BUS, un=BUS_UN, old={'Enterprise and business ownership': 'Business ownership and legal structure', 'Marketing': 'Promotion and advertising', 'Finance': 'Costs, revenue, profit and break-even', 'People and human resources': 'Motivation and leadership', 'Operations': 'Production methods and efficiency', 'External environment and growth': 'Business growth, mergers and takeovers'})
S['gce-business-studies'] = dict(T=BUS, un=BUS_UN, old=S['gcse-business-studies']['old'])

ECON = [
 ('MI', 'The economic problem, scarcity and choice', r'scarcity|opportunity cost|economic problem|factors of production|\bland\b|labour|capital|enterprise|production possibilit|\bPPF\b|\bPPC\b|specialisation|division of labour|economic system|free market|command|mixed economy'),
 ('MI', 'Demand', r'\bdemand\b|demand curve|normal good|inferior|substitute|complement|consumer|utility|income effect'),
 ('MI', 'Supply', r'\bsupply\b|supply curve|producer|cost of production|subsid'),
 ('MI', 'Price determination and markets', r'equilibrium|market price|excess (demand|supply)|shortage|surplus|price mechanism|rationing|signalling|incentive|market'),
 ('MI', 'Elasticity', r'elastic|PED|YED|XED|PES|price elasticity|income elasticity|cross elasticity|inelastic|unitary'),
 ('MI', 'Costs, revenue and the firm', r'fixed cost|variable cost|average cost|marginal cost|economies of scale|diseconomies|revenue|profit|firm|business objective|growth of firms|merger'),
 ('MI', 'Market structures and competition', r'monopol|oligopol|perfect competition|monopolistic|competition|barrier(s)? to entry|concentration ratio|collusion|cartel|price war|contestab|game theory|kinked'),
 ('MI', 'Market failure and externalities', r'market failure|externalit|public good|merit good|demerit|free rider|information (failure|gap)|asymmetric|social cost|social benefit|negative|positive|pollution'),
 ('MI', 'Government intervention and failure', r'intervention|indirect tax|subsid|regulation|price (ceiling|floor|control)|maximum price|minimum price|tradable permit|government failure|nationalis|privatis|competition policy|CMA'),
 ('MI', 'The labour market and wages', r'labour market|wage|minimum wage|living wage|trade union|derived demand|marginal revenue product|discriminat|gender pay|monopsony|workforce|employment'),
 ('MA', 'Economic growth and GDP', r'economic growth|\bGDP\b|gross domestic|national income|real GDP|trend growth|output gap|business cycle|recession|boom|living standards|HDI'),
 ('MA', 'Inflation and price indices', r'inflation|deflation|\bCPI\b|\bRPI\b|price index|cost.push|demand.pull|purchasing power|hyperinflation'),
 ('MA', 'Unemployment', r'unemploy|jobless|claimant count|labour force survey|structural|frictional|cyclical|seasonal|natural rate'),
 ('MA', 'Aggregate demand and aggregate supply', r'aggregate demand|aggregate supply|(?-i:\bAD\b|\bAS\b)|multiplier|accelerator|consumption|investment|savings|keynes|LRAS|SRAS|circular flow|injection|withdrawal|leakage'),
 ('MA', 'Fiscal policy and taxation', r'fiscal|taxation|income tax|\bVAT\b|government spending|budget deficit|national debt|progressive|regressive|proportional|direct tax|indirect tax|austerity|public sector'),
 ('MA', 'Monetary policy, money and banking', r'monetary|interest rate|bank of england|quantitative easing|money supply|central bank|commercial bank|\bMPC\b|bank rate|credit|banking|money'),
 ('MA', 'Supply-side policies', r'supply.side|deregulat|privatis|education and training|infrastructure|incentive|productivity|enterprise zone'),
 ('MA', 'Income, wealth and inequality', r'inequality|poverty|distribution of income|wealth|lorenz|gini|welfare|benefit|redistribut|relative poverty|absolute poverty'),
 ('IN', 'International trade and protectionism', r'international trade|comparative advantage|absolute advantage|terms of trade|tariff|quota|protection|free trade|export|import|WTO|trading bloc|customs union|single market'),
 ('IN', 'Balance of payments and exchange rates', r'balance of payments|current account|exchange rate|depreciat|appreciat|devalu|floating|fixed exchange|euro|sterling|\bpound\b|trade deficit|trade surplus'),
 ('IN', 'Globalisation, development and the EU', r'globali|multinational|development|developing (countr|econom)|aid|fair ?trade|\bEU\b|european union|brexit|emerging|sustainab'),
 ('PF', 'Personal finance and consumer choices', r'personal finance|saving|borrow|credit card|mortgage|loan|APR|AER|pension|insurance|budget|payslip|consumer rights|debt|current account|bank account'),
]
ECON_UN = {'MI': 'Microeconomics: markets and the firm', 'MA': 'Macroeconomics: the national economy', 'IN': 'The international economy', 'PF': 'Personal finance'}
_eold = {'Basic economic problem and markets': 'Price determination and markets', 'Market failure and government intervention': 'Market failure and externalities', 'Macroeconomic objectives': 'Economic growth and GDP', 'Government policy': 'Fiscal policy and taxation', 'International trade and globalisation': 'International trade and protectionism', 'Personal finance and labour market': 'Personal finance and consumer choices'}
S['gcse-economics'] = dict(T=ECON, un=ECON_UN, old=_eold)
S['gce-economics'] = dict(T=ECON, un=ECON_UN, old=_eold, um={'AS1': ['MI'], 'A21': ['MI'], 'AS2': ['MA', 'IN', 'PF'], 'A22': ['MA', 'IN', 'PF']})

POL = [
 ('D', 'Democracy, representation and participation', r'democra|represent|participat|turnout|apathy|referend|citizen|direct democracy|representative'),
 ('D', 'Elections and electoral systems', r'election|electoral|vote|voting|first past the post|FPTP|proportional representation|single transferable|STV|d.hondt|additional member|constituency|ballot|franchise|mandate'),
 ('D', 'Political parties', r'party|parties|manifesto|conservative|labour|liberal democrat|reform|green party|leader|left.wing|right.wing|ideolog|DUP|Sinn F|SDLP|UUP|Alliance|TUV'),
 ('D', 'Pressure groups and the media', r'pressure group|interest group|lobby|campaign|protest|insider|outsider|cause group|sectional|media|newspaper|social media|petition'),
 ('P', 'Parliament: the House of Commons and the Lords', r'parliament|house of commons|house of lords|\bMPs?\b|peers?|backbench|select committee|legislat|bill|act of parliament|scrutin|question time|whip|opposition|speaker'),
 ('P', 'Prime Minister, cabinet and government', r'prime minister|cabinet|minister|executive|government department|civil serv|collective responsibility|individual (ministerial )?responsibility|core executive|reshuffle'),
 ('P', 'The constitution, devolution and the courts', r'constitution|devolution|devolved|supreme court|judiciar|judge|rule of law|sovereignt|scotland|wales|separation of powers|human rights act|judicial'),
 ('N', 'The Northern Ireland Assembly and Executive', r'assembly|executive|\bMLAs?\b|stormont|power.sharing|first minister|petition of concern|d.hondt|consociation|cross.community|good friday|belfast agreement|st andrews|new decade'),
 ('N', 'Local government and public services in Northern Ireland', r'council|local government|councillor|public service|health service|policing|education|community|local'),
 ('N', 'Conflict, identity and community relations', r'identity|nationalis|unionis|loyalis|republican|community relations|segregat|peace|conflict|parade|flag|sectarian|reconciliation'),
 ('R', 'Rights, responsibilities and equality', r'rights|responsibilit|equality|discriminat|human rights|freedom|civil liberties|ECHR|equality commission|minority'),
 ('I', 'The United Nations and international organisations', r'united nations|\bUN\b|NATO|international|global|G7|G20|WTO|sanction|security council|NGO|commonwealth|peacekeep'),
 ('I', 'The European Union and Brexit', r'european union|\bEU\b|brexit|european|protocol|windsor framework|single market|customs union|withdrawal'),
 ('I', 'Comparative politics: the USA', r'\bUSA?\b|united states|american|congress|senate|president|supreme court|federal|constitution of the|amendment|primar(y|ies)|electoral college|republican party|democratic party|governor'),
 ('I', 'Political ideas and ideologies', r'liberalism|conservatism|socialism|ideolog|feminism|nationalism|anarch|ecologism|political (idea|thought)|thinker|locke|mill|burke|marx|hobbes'),
]
POL_UN = {'D': 'Democracy and participation', 'P': 'Parliament and government', 'N': 'Northern Ireland', 'R': 'Rights', 'I': 'International and comparative politics'}
_pold = {'Political systems and democracy': 'Democracy, representation and participation', 'Parliament and government': 'Parliament: the House of Commons and the Lords', 'Northern Ireland politics': 'The Northern Ireland Assembly and Executive', 'Parties and pressure groups': 'Political parties', 'Rights and the constitution': 'Rights, responsibilities and equality', 'Comparative and international politics': 'The United Nations and international organisations'}
S['gcse-government-and-politics'] = dict(T=POL, un=POL_UN, old=_pold)
S['gce-government-and-politics'] = dict(T=POL, un=POL_UN, old=_pold)

S['gcse-digital-technology'] = dict(um={'1': ['1'], '2': ['2'], '4': ['4']}, T=[
 ('1', 'Data and information', r'\bdata\b.{0,20}information|information.{0,20}\bdata\b|knowledge|quality of (data|information)|accurate|up.to.date|relevant'),
 ('1', 'Data storage, file sizes and compression', r'storage|\bbits?\b|\bbytes?\b|kilobyte|megabyte|gigabyte|terabyte|\bKB\b|\bMB\b|\bGB\b|\bTB\b|file size|compress|lossy|lossless|file format|\.(jpe?g|png|mp3|mp4|gif|bmp|pdf)|hard disk|solid state|SSD|optical|flash|cloud storage|backup|archive'),
 ('1', 'Software and operating systems', r'operating system|utility|utilities|application software|system software|user interface|GUI|command line|menu.driven|device driver|multi.?task|memory management|open source|proprietary|licen[cs]e|firmware|bespoke|off.the.shelf|apps?\b'),
 ('1', 'Hardware: CPU, memory and devices', r'\bCPU\b|processor|clock speed|cores?\b|cache|RAM|ROM|primary memory|secondary storage|virtual memory|input device|output device|sensor|touch ?screen|printer|scanner|motherboard|GPU|embedded|peripheral'),
 ('1', 'Networks, topologies and cloud computing', r'network|LAN|WAN|PAN|topolog|star|bus|mesh|ring|router|switch|hub|NIC|modem|wireless|wi.?fi|bluetooth|bandwidth|ethernet|client.server|peer.to.peer|cloud computing|internet of things|IoT|server|mobile (network|broadband)|4G|5G'),
 ('1', 'Data transfer and protocols', r'protocol|TCP|IP address|HTTP|HTTPS|FTP|SMTP|POP|IMAP|packet|transmission|serial|parallel|simplex|duplex|MAC address|DNS|URL|streaming|VoIP'),
 ('1', 'Cyber security threats and protection', r'malware|virus|worm|trojan|ransomware|spyware|phishing|pharming|hack|denial of service|DoS|social engineering|shoulder surfing|firewall|anti.?virus|encrypt|password|biometric|two.factor|authentication|access (rights|levels)|penetration test|security|cyber'),
 ('1', 'Online safety and digital citizenship', r'cyberbully|online safety|digital footprint|grooming|identity theft|privacy setting|e.?safety|trolling|sexting|fake news|social network|cyberspace|online behaviour|netiquette'),
 ('1', 'Legal and ethical issues', r'data protection|GDPR|computer misuse|copyright|designs and patents|freedom of information|legislation|\blaw\b|\bact\b|ethic|digital divide|surveillance|censorship|AI\b|artificial intelligence'),
 ('1', 'Environmental and health issues', r'environment|e.?waste|recycl|carbon footprint|energy consumption|power consumption|health|RSI|repetitive strain|eye ?strain|posture|ergonomic|disposal'),
 ('2', 'Database design: tables, fields and keys', r'database|table|field|record|primary key|foreign key|relationship|one.to.many|data type|entity|flat.?file|relational|normalis|attribute|redundan'),
 ('2', 'Validation, queries, forms and reports', r'validation|presence check|range check|length check|format check|lookup|verification|query|queries|search criteria|(?-i:\bAND\b|\bOR\b)|sort|report|\bforms?\b|calculated field|wildcard|SQL|parameter'),
 ('2', 'Digital images and graphics', r'image|pixel|resolution|bitmap|vector graphic|colour depth|crop|resize|layer|filter|photo|graphic|dpi'),
 ('2', 'Digital sound and video', r'sound|audio|sample rate|sampling|bit depth|video|frame rate|codec|MP3|WAV|MP4|edit(ing)? (sound|video)|timeline|transition|soundtrack'),
 ('2', 'Animation and interactive multimedia', r'animation|tween|keyframe|frame|multimedia|interactiv|hotspot|button|rollover|navigation|storyboard|presentation'),
 ('2', 'Web authoring: HTML, CSS and site design', r'website|web ?page|HTML|CSS|hyperlink|tag|<|style ?sheet|home page|navigation bar|browser|web design|accessib|meta|site map|template'),
 ('4', 'Number systems: binary and hexadecimal', r'binary|hexadecimal|denary|base (2|10|16)|\bhex\b|two.s complement|overflow|shift|nibble|convert'),
 ('4', 'Representing text, images and sound', r'ASCII|Unicode|character set|bitmap|resolution|colour depth|sample rate|bit depth|metadata|representation'),
 ('4', 'Software development approaches', r'waterfall|agile|iterative|prototyp|RAD|rapid application|software development life cycle|SDLC|analysis|design|implementation|evaluation|maintenance|scrum|methodolog|user requirements'),
 ('4', 'Algorithms: flowcharts and pseudocode', r'algorithm|flowchart|pseudo.?code|decomposition|abstraction|computational thinking|trace table|dry run|structure diagram'),
 ('4', 'Searching and sorting', r'linear search|binary search|bubble sort|insertion sort|merge sort|sort|search'),
 ('4', 'Programming constructs: sequence, selection and iteration', r'sequence|selection|iteration|(?-i:\bIF\b|\bELSE\b|\bFOR\b|\bWHILE\b|\bREPEAT\b)|loop|switch|case statement|nested|count.controlled|condition.controlled|operator|comparison|modulus|DIV|MOD'),
 ('4', 'Variables, data types and data structures', r'variable|constant|data type|integer|string|boolean|real|float|char|array|list|record|structure|declar|assign|index|2D'),
 ('4', 'Subprograms, classes and objects', r'subprogram|procedure|function|parameter|return|local|global|scope|class|object|method|attribute|instance|encapsulat|inherit|event.driven|event handler'),
 ('4', 'Testing, errors and debugging', r'test(ing)?|test data|normal|boundary|extreme|erroneous|invalid|syntax error|logic error|run.?time error|debug|breakpoint|watch|step through'),
 ('4', 'Translators and development tools', r'compiler|interpreter|assembler|translator|IDE|integrated development|high.level|low.level|machine code|object code|source code|library'),
 ('4', 'Boolean logic and logic gates', r'logic gate|AND gate|OR gate|NOT gate|truth table|boolean|NAND|NOR|XOR|logic circuit|logic expression'),
], un={'1': 'Unit 1: Digital Technology', '2': 'Unit 2: Digital Authoring Concepts', '4': 'Unit 4: Digital Development Concepts'})

S['gce-digital-technology'] = dict(um={'AS1': ['AS1'], 'AS2': ['AS2'], 'A21': ['A21'], 'A22': ['A22']}, T=[
 ('AS1', 'Approaches to systems development', r'waterfall|agile|spiral|iterative|prototyp|RAD|SDLC|life cycle|feasibility|methodolog|scrum|extreme programming|end.user development'),
 ('AS1', 'Analysis and requirements', r'requirement|analysis|fact.?finding|interview|questionnaire|observation|document (analysis|review)|stakeholder|functional|non.functional|DFD|data flow|ERD|use case|UML'),
 ('AS1', 'Design, HCI and user interfaces', r'HCI|human.computer|interface|usability|accessib|design|GUI|menu|form|natural language|speech|gesture|ergonomic|user experience|UX'),
 ('AS1', 'Testing, implementation and maintenance', r'test|black.box|white.box|alpha|beta|acceptance|implementation|changeover|direct|parallel|phased|pilot|maintenance|corrective|adaptive|perfective|documentation|training'),
 ('AS1', 'Programming concepts', r'program|algorithm|variable|loop|selection|iteration|array|function|procedure|parameter|object|class|pseudo|flowchart|data type'),
 ('AS2', 'Data representation and number systems', r'binary|hexadecimal|two.s complement|floating point|mantissa|exponent|normalis|ASCII|Unicode|character set|sign and magnitude|BCD|overflow'),
 ('AS2', 'Computer architecture and hardware', r'CPU|processor|register|fetch|execute|von neumann|bus|ALU|control unit|cache|clock|RAM|ROM|memory|storage|input|output|peripheral|embedded|pipelin|parallel processing|GPU'),
 ('AS2', 'Software and operating systems', r'operating system|utility|software|compiler|interpreter|assembler|translator|scheduling|memory management|virtual memory|interrupt|paging|device driver|open source|licen'),
 ('AS2', 'Networks and communication', r'network|LAN|WAN|topolog|protocol|TCP|IP|OSI|layer|packet|router|switch|bandwidth|wireless|client.server|peer.to.peer|internet|DNS|transmission|cloud'),
 ('AS2', 'Databases and data management', r'database|relational|normalis|primary key|foreign key|entity|SQL|query|table|data integrity|validation|verification|DBMS|data dictionary'),
 ('A21', 'Information systems and data', r'information system|data warehouse|data mining|big data|management information|decision support|expert system|knowledge|MIS|transaction processing|data'),
 ('A21', 'Databases and SQL', r'SQL|SELECT|JOIN|normalis|relational|entity relationship|ERD|third normal|database|referential integrity|DDL|DML|index|transaction|ACID|concurrent|locking'),
 ('A21', 'Security, legislation and ethics', r'security|encrypt|firewall|malware|hacking|backup|recovery|disaster|authentication|access control|legislation|data protection|GDPR|computer misuse|copyright|ethic|privacy|freedom of information'),
 ('A21', 'Emerging and current technologies', r'emerging|artificial intelligence|\bAI\b|machine learning|virtual reality|augmented reality|blockchain|internet of things|IoT|robot|cloud computing|quantum|3D print|wearable|smart|e.?commerce|digital currenc'),
 ('A22', 'Programming and algorithms', r'program|algorithm|search|sort|recursion|stack|queue|tree|linked list|object|class|inherit|polymorph|encapsul|complexity|big.?O'),
], un={'AS1': 'AS 1: Approaches to systems development', 'AS2': 'AS 2: Fundamentals of digital technology', 'A21': 'A2 1: Information systems', 'A22': 'A2 2: Application development'})

S['gce-software-systems-development'] = dict(um={'AS1': ['AS1'], 'A21': ['A21']}, T=[
 ('AS1', 'Object-oriented concepts and classes', r'object.oriented|class|object|method|attribute|property|constructor|instance|encapsulat|inherit|polymorph|overload|overrid|abstract|interface'),
 ('AS1', 'Programming constructs and data types', r'variable|constant|data type|integer|string|boolean|double|char|selection|iteration|loop|(?-i:\bif\b)|switch|operator|expression'),
 ('AS1', 'Data structures', r'array|list|record|structure|stack|queue|2D|collection|index|dictionary|linked list|tree'),
 ('AS1', 'Algorithms: searching and sorting', r'algorithm|search|sort|bubble|insertion|binary|linear|merge|quick|pseudo.?code|flowchart|trace'),
 ('AS1', 'Event-driven programming and user interfaces', r'event|GUI|form|button|textbox|label|control|handler|user interface|click|interface design|HCI'),
 ('AS1', 'Testing, errors and debugging', r'test|syntax|logic error|run.?time|exception|debug|breakpoint|watch|test data|boundary|erroneous|validation|try|catch'),
 ('A21', 'Software development methodologies', r'waterfall|agile|scrum|spiral|RAD|iterative|prototyp|life cycle|methodolog|extreme programming|DSDM|kanban|sprint'),
 ('A21', 'Analysis, requirements and modelling', r'requirement|analysis|use case|UML|class diagram|sequence diagram|activity diagram|state|DFD|data flow|ERD|feasibility|stakeholder|specification'),
 ('A21', 'Design and data management', r'design|database|SQL|normalis|relational|primary key|foreign key|table|file|serialis|data storage|query'),
 ('A21', 'Testing, quality and maintenance', r'test|quality|ISO|unit testing|integration|system testing|acceptance|black.box|white.box|maintenance|review|walkthrough|inspection|metric|regression'),
 ('A21', 'Project management and teams', r'project management|gantt|PERT|critical path|risk|team|version control|configuration|estimation|milestone|deliverable|resource'),
 ('A21', 'Security, ethics and legislation', r'security|encrypt|authentication|password|ethic|legislation|data protection|GDPR|copyright|licen|professional|code of conduct|BCS'),
], un={'AS1': 'AS 1: Introduction to object-oriented development', 'A21': 'A2 1: Systems development'})

S['gce-professional-business-services'] = dict(T=[
 ('E', 'The PBS sector, careers and skills', r'professional business services sector|PBS sector|careers?|skills?|qualification|CPD|continuing professional|professional bod|apprentice|graduate|employab|recruitment agenc'),
 ('E', 'Business organisation and ownership', r'sole trader|partnership|limited (company|liability)|\bplc\b|\bLLP\b|franchis|ownership|stakeholder|objectives?'),
 ('E', 'Markets, growth and strategic analysis (SWOT, PESTLE)', r'SWOT|PEST|PESTLE|market growth|market share|expan|diversif|growth|competit|opportunit|threat|strength|weakness|external environment|economic'),
 ('E', 'Marketing and customer needs', r'marketing|market research|promot|advertis|brand|segment|target market|customer (needs|satisfaction|loyalty)|social media'),
 ('F', 'Financial statements and ratio analysis', r'income statement|statement of financial position|balance sheet|ratio|gross profit|net profit|liquidity|current ratio|acid test|gearing|return on capital|ROCE'),
 ('F', 'Financial decision making and investment', r'financial (data|decision|information)|investment appraisal|payback|average rate of return|\bARR\b|net present value|\bNPV\b|break.?even|budget|cash ?flow|forecast|sources of finance|loan|cost'),
 ('T', 'Communication technology and e-business', r'web conferenc|video conferenc|email|intranet|extranet|cloud|communication(s)? (technolog|method|system)|online booking|e.?commerce|e.?business|mobile|app\b|website|social media communication'),
 ('T', 'Data, security and legislation', r'security|secure socket|SSL|encrypt|firewall|password|authentication|cyber|hack|malware|data protection|GDPR|computer misuse|legislation|biometric|digital certificate'),
 ('P', 'Leadership and management styles', r'leadership|autocratic|democratic|laissez|paternalis|management style|manager|decision.making|delegat|empower'),
 ('P', 'Motivation, performance review and HR', r'motivat|performance (review|appraisal|management)|appraisal|training|recruit|induction|reward|incentive|maslow|herzberg|staff survey|employee|morale|retention'),
 ('P', 'Teams, change and organisational culture', r'team|change|culture|restructur|conflict|resistance|communication between|organisational structure|hierarch|span of control'),
 ('P', 'Quality and customer service', r'customer service|customer satisfaction|quality|complaint|TQM|kaizen|benchmark|service standards|customer experience|feedback'),
], un={'E': 'Business environment', 'F': 'Finance', 'T': 'Technology', 'P': 'People and performance'},
 old={'The professional business services sector': 'The PBS sector, careers and skills', 'Business environment and ethics': 'Markets, growth and strategic analysis (SWOT, PESTLE)', 'Finance and accounting': 'Financial decision making and investment', 'Law and legal services': 'Data, security and legislation', 'Clients, communication and teamwork': 'Teams, change and organisational culture', 'Technology and data': 'Communication technology and e-business'})

S['gcse-business-and-communication-systems'] = dict(T=[
 ('B', 'Business organisations and the environment', r'sole trader|partnership|limited|plc|stakeholder|objective|aim|sector|external|competition|economy|ownership|location'),
 ('B', 'Functional areas and job roles', r'functional area|department|human resources|finance|marketing|production|administration|sales|job role|manager|supervisor|operative|organisation chart'),
 ('B', 'Recruitment and employment', r'recruit|job (description|specification|advert)|person specification|interview|application|CV|training|induction|appraisal|contract|employment|rights'),
 ('W', 'The workplace and working practices', r'office|workplace|layout|open.plan|cellular|hot.?desk|teleworking|homeworking|flexi.?time|part.time|job share|ergonomic|health and safety|working practices|remote'),
 ('C', 'Communication methods and barriers', r'communicat|letter|memo|email|report|notice|meeting|agenda|minutes|video.?conferenc|telephone|written|oral|verbal|visual|barrier|internal|external|social media|newsletter'),
 ('C', 'ICT systems: hardware and software', r'hardware|software|input|output|storage|printer|scanner|application|word processing|spreadsheet|database|presentation|DTP|desktop publishing|web|operating system|cloud'),
 ('C', 'Networks and e-business', r'network|LAN|WAN|internet|intranet|extranet|e.?commerce|e.?business|online|website|wireless|broadband|mobile|cloud'),
 ('D', 'Data security, back-up and the law', r'security|password|encrypt|virus|malware|hack|backup|back.up|firewall|data protection|GDPR|computer misuse|copyright|health and safety|legislation|access rights'),
 ('M', 'Marketing and customer service', r'marketing|market research|advert|promot|customer service|customer|brand|website|social media|product|price|e.?marketing'),
], un={'B': 'Business', 'W': 'Workplace', 'C': 'Communication and ICT', 'D': 'Data and the law', 'M': 'Marketing'},
 old={'The business environment': 'Business organisations and the environment', 'Communication systems': 'Communication methods and barriers', 'ICT in business': 'ICT systems: hardware and software', 'Data, security and the law': 'Data security, back-up and the law', 'Administration and the workplace': 'The workplace and working practices', 'Marketing and customer service': 'Marketing and customer service'})
