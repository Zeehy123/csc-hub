"""SAMPLE questions to get the app started. Replace or extend them with your
lecturers' past questions in the Django admin (Exam items).

Formats
  mcq:      (topic_order, question, [4 options], index_of_correct, explanation, difficulty)
  theory:   (topic_order, question, marks, model_answer, marking_scheme, difficulty)
  scenario: {'topic': order, 'title': str, 'case': str,
             'parts': [(question, marks, model_answer, marking_scheme), ...]}
"""

QUESTIONS = {
    # ------------------------------------------------------------------ CSC 405
    'CSC 405': {
        'mcq': [
            (3, 'Which form of intellectual property protects the original expression of a program\'s source code?',
             ['Trademark', 'Copyright', 'Domain registration', 'Franchise licence'], 1,
             'Copyright protects original expression (such as source code and documentation). Trademarks protect brand identifiers and patents protect inventions.', 'easy'),
            (4, 'Collecting only the personal data that is needed for a stated purpose is the principle of:',
             ['Data redundancy', 'Data mining', 'Data minimisation', 'Data hiding'], 2,
             'Data minimisation is a core data-protection principle: limit collection to what is necessary for the purpose.', 'medium'),
            (6, 'Software released under a permissive licence such as the MIT licence generally allows you to:',
             ['Use it only for non-commercial teaching',
              'Use, modify and redistribute it, even in proprietary products, if you keep the licence notice',
              'Redistribute it only without its source code', 'Use it only after paying royalties'], 1,
             'Permissive licences impose minimal conditions, mainly preserving the copyright and licence notice.', 'medium'),
            (8, 'A person who reports unethical or illegal conduct inside their organisation to the authorities or the public is a:',
             ['Whistleblower', 'Auditor', 'Hacktivist', 'Spammer'], 0,
             'Whistleblowing is reporting wrongdoing within an organisation. Professionals must weigh loyalty against the public interest.', 'easy'),
            (5, 'Which Nigerian law is the main statute dealing with offences such as cyberstalking, identity theft and unauthorised access to computer systems?',
             ['Companies and Allied Matters Act', 'Evidence Act', 'Land Use Act',
              'Cybercrimes (Prohibition, Prevention, etc.) Act, 2015'], 3,
             'The Cybercrimes (Prohibition, Prevention, etc.) Act 2015 (as amended) is Nigeria\'s principal cybercrime law.', 'medium'),
        ],
        'theory': [
            (3, 'Differentiate between copyright, patent and trademark, giving one software-related example of each.', 10,
             'COPYRIGHT protects original works of authorship, such as source code, documentation and interface text or graphics. It arises automatically on creation and protects the expression, not the underlying idea. Example: the source code of a mobile app.\n\n'
             'PATENT protects a new, inventive and useful invention or process. It must be applied for and granted, and lasts for a limited term. Example: a novel data-compression method implemented as a technical process (software patentability varies by country).\n\n'
             'TRADEMARK protects names, logos and slogans that identify the source of goods or services. It can be renewed and lasts as long as it is used and maintained. Example: the name and logo of a messaging app.\n\n'
             'Key differences: what is protected, how the right is obtained (automatic vs registered), and how long it lasts.',
             '2 marks per definition (6). 1 mark per correct software example (3). 1 mark for a clear comparison of how each right is obtained or how long it lasts.', 'medium'),
            (2, 'Explain why professional codes of ethics are important in computing and discuss two principles found in a code such as the ACM Code of Ethics.', 8,
             'IMPORTANCE: they guide decisions in situations the law does not cover; build public trust in the profession; set shared standards and accountability; give professionals support when resisting unethical pressure; and provide a basis for disciplinary action.\n\n'
             'TWO PRINCIPLES (examples): (1) Avoid harm: computing professionals should consider the consequences of their work and avoid harming users, society and the environment. (2) Respect privacy and confidentiality: personal data should be collected, used and shared only in ways that respect the people it belongs to. Others: be honest and trustworthy, honour intellectual property, contribute to society.',
             'Up to 4 marks for importance (1 per valid point). 2 marks each for two principles (1 for naming, 1 for explaining).', 'medium'),
        ],
        'scenario': [
            {
                'topic': 4, 'title': 'Unencrypted customer data',
                'case': 'Ada is a junior developer at a fintech startup in Lagos. While reviewing the code before a product launch, she finds that customers\' names, phone numbers and transaction histories are sent unencrypted to a third-party analytics vendor. When she raises it, her manager says: "We launch on Friday. Ignore it, we will fix it later."',
                'parts': [
                    ('Identify the ethical issues involved in this situation.', 4,
                     'Privacy and confidentiality of customers\' personal and financial data; the duty to avoid harm (exposed data can lead to fraud); honesty and transparency, since customers are not told their data is shared this way; professional integrity versus pressure from an employer; the conflict between a business deadline and public interest.',
                     '1 mark per valid issue that is explained (maximum 4).'),
                    ('Outline the steps Ada should take.', 4,
                     '1) Document exactly what she found. 2) Re-raise it in writing, explaining the risk and proposing a quick fix such as enabling encryption (TLS) or removing personal fields before sending. 3) Escalate to a senior engineer, the security lead or the data protection officer. 4) Refuse to ship the unprotected flow if it remains unresolved, referring to the professional code of ethics. 5) As a last resort, consider reporting externally to the regulator, keeping records to protect herself.',
                     '1 mark per sensible step in a logical order (maximum 4).'),
                    ('What legal and regulatory risks does the company face?', 4,
                     'Breach of data protection law (for example the Nigeria Data Protection Act 2023 requires lawful processing and appropriate security safeguards, including for data shared with processors); sanctions or fines from the data protection regulator; civil claims from affected customers; breach of contract or of financial-sector rules; serious reputational damage and loss of customer trust.',
                     '1 mark per distinct risk with a short explanation (maximum 4).'),
                ],
            },
        ],
    },

    # ------------------------------------------------------------------ INS 401
    'INS 401': {
        'mcq': [
            (1, 'Which of the following best describes a project?',
             ['An ongoing routine operation with no end date',
              'A temporary endeavour with a defined start and end that creates a unique product, service or result',
              'A permanent department of an organisation', 'A task repeated daily'], 1,
             'Projects are temporary and unique; operations are ongoing and repetitive.', 'easy'),
            (4, 'The critical path in a project network is:',
             ['The path with the most activities', 'The shortest path through the network',
              'The longest-duration path, which determines the minimum project duration', 'The path with the lowest cost'], 2,
             'Any delay on a critical-path activity delays the whole project.', 'medium'),
            (4, 'In PERT, the expected duration of an activity (O = optimistic, M = most likely, P = pessimistic) is:',
             ['(O + 4M + P) / 6', '(O + M + P) / 3', '(O + P) / 2', '(4O + M + P) / 6'], 0,
             'PERT uses a weighted average that gives the most likely estimate four times the weight of the other two.', 'medium'),
            (3, 'A Work Breakdown Structure (WBS) is used to:',
             ['Rank team members by seniority', 'Decompose the project scope into smaller, manageable work packages',
              'Calculate the net present value', 'Record defects found in testing'], 1,
             'The WBS breaks the total scope into deliverables and work packages that can be estimated and assigned.', 'easy'),
            (6, 'Buying insurance against a possible loss is an example of which risk response?',
             ['Avoidance', 'Mitigation', 'Transfer', 'Acceptance'], 2,
             'Transfer shifts the impact of a risk to a third party, for example through insurance, warranties or outsourcing.', 'medium'),
        ],
        'theory': [
            (1, 'Describe the phases of the project life cycle.', 8,
             'INITIATION: define the idea, carry out a feasibility study, identify stakeholders and approve a project charter.\n'
             'PLANNING: define scope and the WBS, build the schedule and budget, plan quality, resources, communication and risk.\n'
             'EXECUTION: carry out the work, manage the team and deliver the outputs.\n'
             'MONITORING AND CONTROL: track progress against the plan, manage changes and quality, and take corrective action (runs alongside execution).\n'
             'CLOSURE: hand over deliverables, get acceptance, release resources and record lessons learned.',
             'Up to 2 marks per phase (1 for naming, 1 for describing) for four phases = 8.', 'easy'),
            (6, 'Explain the risk management process and give one example of each response strategy: avoid, mitigate, transfer and accept.', 10,
             'PROCESS: (1) identify risks; (2) analyse them, qualitatively or quantitatively, by probability and impact; (3) plan responses; (4) implement the responses; (5) monitor and review risks throughout the project.\n\n'
             'STRATEGIES: AVOID: remove the cause, for example dropping an unproven technology for a mature one. MITIGATE: reduce probability or impact, for example extra testing or cross-training team members. TRANSFER: pass the impact to a third party, for example insurance or a fixed-price contract. ACCEPT: do nothing now, but allow for it, for example a contingency reserve for minor risks.',
             '5 marks for the process (1 per step). 5 marks for the strategies (definition and example, 1.25 each).', 'medium'),
        ],
        'scenario': [
            {
                'topic': 8, 'title': 'The student portal under pressure',
                'case': 'A university\'s IT unit is building a student portal with 5 developers, a six-month schedule and a budget of ₦12 million. At the end of month two, the lead developer resigns, and the registrar asks for three new features that were not in the original scope.',
                'parts': [
                    ('Identify and classify two risks now facing the project.', 4,
                     'RESOURCE RISK: loss of the lead developer causes delays and loss of knowledge. SCOPE RISK: unapproved extra features (scope creep) threaten the schedule and the budget. Also acceptable: schedule risk (the deadline is now at risk) and budget risk (hiring a replacement or overtime costs).',
                     '2 marks per risk (1 for identifying and classifying it, 1 for the likely impact).'),
                    ('Explain how the project manager should handle the new feature requests.', 4,
                     'Apply the change control process: record the request; assess its impact on scope, time, cost, quality and risk; present it to the change control board or sponsor for approval, rejection or deferral (for example to phase 2); if approved, update the scope, schedule and budget baselines and communicate the change to all stakeholders.',
                     '1 mark per step in the change control process (maximum 4).'),
                    ('Suggest how scheduling tools and techniques can help the project recover.', 4,
                     'Update the network diagram and critical path to see the real impact. Revise the Gantt chart. Crash the schedule by adding resources to critical activities, or fast-track by running activities in parallel, noting the extra cost and risk. Level or reassign resources, bring in a contractor and cross-train the team.',
                     '1 mark per valid technique with a short explanation (maximum 4).'),
                ],
            },
        ],
    },

    # ------------------------------------------------------------------ CSC 437
    'CSC 437': {
        'mcq': [
            (2, 'Which uninformed search strategy is guaranteed to find the shallowest goal node first?',
             ['Depth-first search', 'Breadth-first search', 'Hill climbing', 'Greedy best-first search'], 1,
             'Breadth-first search expands nodes level by level, so the shallowest goal is found first.', 'medium'),
            (3, 'In A* search, the evaluation function is:',
             ['f(n) = h(n)', 'f(n) = g(n)', 'f(n) = g(n) + h(n)', 'f(n) = g(n) − h(n)'], 2,
             'g(n) is the cost so far and h(n) is the heuristic estimate of the remaining cost.', 'medium'),
            (3, 'A heuristic h(n) is admissible if it:',
             ['Always overestimates the cost to the goal', 'Never overestimates the true cost to reach the goal',
              'Is always equal to zero', 'Depends on the path taken'], 1,
             'Admissible heuristics are optimistic. With an admissible heuristic, A* tree search returns an optimal solution.', 'medium'),
            (6, 'Training a model on labelled input–output pairs is called:',
             ['Unsupervised learning', 'Reinforcement learning', 'Supervised learning', 'Clustering'], 2,
             'Supervised learning learns a mapping from inputs to known outputs (labels).', 'easy'),
            (1, 'A rational agent is one that:',
             ['Always acts randomly',
              'Selects the action expected to maximise its performance measure, given its percept history',
              'Only works in fully observable environments', 'Never learns'], 1,
             'Rationality is about maximising expected performance given what the agent knows.', 'medium'),
        ],
        'theory': [
            (1, 'Define an intelligent agent and describe three types of agent.', 9,
             'DEFINITION: an agent perceives its environment through sensors and acts on it through actuators to achieve its goals.\n\n'
             'TYPES: SIMPLE REFLEX: acts on the current percept using condition-action rules and has no memory (e.g. a thermostat). MODEL-BASED REFLEX: keeps an internal state to track parts of the world it cannot see. GOAL-BASED: chooses actions by searching or planning towards goals. UTILITY-BASED: also compares how good the outcomes are, so it can handle trade-offs. LEARNING AGENT: improves its performance from experience.',
             '3 marks for the definition. 2 marks each for three types (1 for the name, 1 for the description or example).', 'easy'),
            (3, 'Compare uninformed and informed search strategies, with two examples of each.', 8,
             'UNINFORMED search uses only the problem definition and has no knowledge of how close a state is to the goal. Examples: breadth-first, depth-first, uniform-cost and iterative deepening.\n\n'
             'INFORMED search uses a heuristic h(n) to estimate the distance to the goal and so explores the most promising nodes first. Examples: greedy best-first search and A*.\n\n'
             'Comparison: informed search usually expands far fewer nodes, but needs a good heuristic and uses it to trade off optimality and speed. Uninformed search is simple and general but can be very inefficient on large spaces.',
             '2 marks per definition (4). 2 marks for examples. 2 marks for a clear comparison.', 'medium'),
        ],
        'scenario': [
            {
                'topic': 3, 'title': 'Route finding in Lagos',
                'case': 'A delivery startup wants an AI route-finding system for Lagos. The city is modelled as a graph of junctions connected by roads, and each road has an estimated travel time that changes with traffic.',
                'parts': [
                    ('Formulate this as a search problem by stating the states, initial state, actions, goal test and path cost.', 5,
                     'STATES: the junctions (locations). INITIAL STATE: the junction where the rider starts. ACTIONS: travel along a road to a neighbouring junction. GOAL TEST: the current junction is the delivery destination. PATH COST: the total travel time of the roads used.',
                     '1 mark for each of the five components.'),
                    ('Which algorithm would you choose, and which heuristic would you use? Justify your choice.', 4,
                     'Use A*. A suitable heuristic is the straight-line distance between the current junction and the destination divided by the maximum possible speed. It never overestimates the real travel time, so it is admissible and A* finds the fastest route while expanding far fewer junctions than uniform-cost search. Breadth-first and depth-first search ignore travel times, so they are unsuitable.',
                     '1 mark for A*. 2 marks for a reasonable admissible heuristic. 1 mark for the justification.'),
                    ('Give two limitations of the system and one ethical concern.', 3,
                     'LIMITATIONS: traffic changes constantly, so travel-time estimates become outdated and routes must be recomputed with live data; estimates may be inaccurate, and searching a very large road network needs efficient computation. ETHICAL CONCERN: tracking riders\' locations raises privacy issues; routing may also push heavy traffic through residential streets.',
                     '1 mark for each of two limitations and 1 mark for an ethical concern.'),
                ],
            },
        ],
    },

    # ------------------------------------------------------------------ CSC 427
    'CSC 427': {
        'mcq': [
            (2, 'The bisection method requires:',
             ['A function with a derivative at every point',
              'A continuous function and an interval [a, b] where f(a) · f(b) < 0',
              'Two starting guesses that are very close together', 'A linear function'], 1,
             'A sign change on a continuous function guarantees a root in the interval (Intermediate Value Theorem).', 'easy'),
            (2, 'The Newton–Raphson iteration for solving f(x) = 0 is:',
             ['x(n+1) = x(n) − f′(x(n)) / f(x(n))', 'x(n+1) = x(n) + f(x(n)) / f′(x(n))',
              'x(n+1) = x(n) − f(x(n)) / f′(x(n))', 'x(n+1) = f(x(n)) · f′(x(n))'], 2,
             'Newton–Raphson follows the tangent line to the x-axis: x(n+1) = x(n) − f(x(n)) / f′(x(n)).', 'medium'),
            (6, 'Euler\'s method for y′ = f(x, y) with step size h gives:',
             ['y(n+1) = y(n) + h · f(x(n), y(n))', 'y(n+1) = y(n) − h · f(x(n), y(n))',
              'y(n+1) = h · f(x(n+1), y(n+1))', 'y(n+1) = y(n) / h'], 0,
             'Euler\'s method moves along the tangent for one step: y(n+1) = y(n) + h f(x(n), y(n)).', 'medium'),
            (5, 'The trapezoidal rule approximates a definite integral by:',
             ['Fitting parabolas through groups of three points',
              'Using straight-line segments to form trapezoids under the curve',
              'Differentiating the function numerically', 'Solving a system of linear equations'], 1,
             'Simpson\'s rule is the one that uses parabolas.', 'easy'),
            (1, 'Truncation error arises mainly from:',
             ['The limited number of digits used to store numbers',
              'Approximating an infinite process (such as a Taylor series) with a finite one',
              'Typing mistakes in the program', 'Hardware failure'], 1,
             'Round-off error comes from finite-digit arithmetic. Truncation error comes from the method itself.', 'medium'),
        ],
        'theory': [
            (1, 'Explain round-off error and truncation error, with an example of each.', 8,
             'ROUND-OFF ERROR comes from storing numbers with a finite number of digits. For example, 1/3 stored as 0.3333, or 0.1, which cannot be represented exactly in binary floating point. It can accumulate over many operations, and subtracting nearly equal numbers can make it much worse.\n\n'
             'TRUNCATION ERROR comes from replacing an infinite or exact process by a finite one. For example, cutting a Taylor series after a few terms (sin x ≈ x − x³/6), or replacing a derivative by a finite difference.\n\n'
             'Round-off error comes from the arithmetic, truncation error from the method. The two together make up the total error, and reducing the step size lowers truncation error but can increase round-off error.',
             '2 marks per definition (4). 1 mark per example (2). 2 marks for the comparison.', 'medium'),
            (3, 'Describe Gaussian elimination with partial pivoting and explain why pivoting is important.', 10,
             'Write the system as an augmented matrix [A | b].\n'
             'FORWARD ELIMINATION: for each column, look at the entries on and below the diagonal, choose the one with the largest absolute value (partial pivoting) and swap its row into the pivot position. Then subtract multiples of the pivot row from the rows below, to create zeros under the pivot.\n'
             'BACK SUBSTITUTION: with the upper-triangular system, solve for the last unknown first and work upwards.\n\n'
             'WHY PIVOT: a zero pivot makes elimination impossible, and a very small pivot produces huge multipliers that magnify round-off errors. Choosing the largest pivot keeps the multipliers at most 1 in size, which makes the method far more stable.',
             'Forward elimination 4 marks, pivoting rule 2, back substitution 2, importance of pivoting 2.', 'hard'),
        ],
        'scenario': [
            {
                'topic': 6, 'title': 'Cooling coffee',
                'case': 'An engineer models the cooling of a cup of coffee with Newton\'s law of cooling: dT/dt = −k(T − Ta), where the room temperature is Ta = 25 °C, k = 0.1 per minute, and the initial temperature is T(0) = 90 °C.',
                'parts': [
                    ('Use Euler\'s method with step size h = 1 minute to estimate T(1).', 4,
                     'T(1) ≈ T(0) + h · f(T(0)) = 90 + 1 × (−0.1)(90 − 25) = 90 − 6.5 = 83.5 °C.',
                     '1 mark for the Euler formula, 2 for correct substitution, 1 for the final answer.'),
                    ('The exact solution is T(t) = 25 + 65e^(−0.1t). Find the exact T(1) and the error of your Euler estimate.', 4,
                     'T(1) = 25 + 65e^(−0.1) = 25 + 65 × 0.904837 ≈ 83.81 °C. Error ≈ 83.81 − 83.5 ≈ 0.31 °C.',
                     '2 marks for the exact value and 2 marks for the error.'),
                    ('Suggest two ways to reduce the error.', 3,
                     'Use a smaller step size (Euler\'s error shrinks roughly in proportion to h). Use a higher-order method such as improved Euler (Heun) or fourth-order Runge–Kutta. An adaptive step size is also acceptable.',
                     '1 mark for each of two valid ways and 1 mark for the explanation.'),
                ],
            },
        ],
    },

    # ------------------------------------------------------------------ CSC 413
    'CSC 413': {
        'mcq': [
            (8, 'Which software process builds the product in short iterations with frequent customer feedback?',
             ['Waterfall', 'Agile', 'Big-bang integration', 'V-model'], 1,
             'Agile methods such as Scrum deliver working increments in short cycles and adapt to feedback.', 'easy'),
            (3, 'Which UML diagram shows the interactions between users (actors) and the functions of a system?',
             ['Class diagram', 'Sequence diagram', 'Use case diagram', 'State diagram'], 2,
             'Use case diagrams capture what the system does for its actors.', 'easy'),
            (6, 'Testing individual functions or classes in isolation is called:',
             ['Integration testing', 'Unit testing', 'Acceptance testing', 'Regression testing'], 1,
             'Unit tests check the smallest testable parts of a program in isolation.', 'easy'),
            (2, 'Which of these is a non-functional requirement?',
             ['The system shall let a student register for courses', 'The system shall generate a result transcript',
              'The system shall respond to any search within 2 seconds', 'The system shall allow lecturers to upload scores'], 2,
             'Non-functional requirements describe qualities such as performance, security and usability.', 'medium'),
            (4, 'The MVC architectural pattern separates an application into:',
             ['Memory, Variables, Control', 'Model, View, Controller', 'Module, Version, Cache', 'Main, Visual, Compiler'], 1,
             'Model (data and rules), View (presentation) and Controller (handles input).', 'easy'),
        ],
        'theory': [
            (1, 'Compare the waterfall model and agile development, and state when each is most appropriate.', 10,
             'WATERFALL: sequential phases (requirements, design, implementation, testing, maintenance) with heavy documentation. Changes are costly and the customer sees the product late. Best when requirements are stable and well understood, or in safety-critical or regulated projects.\n\n'
             'AGILE: iterative increments (e.g. sprints) with continuous customer collaboration and frequent working releases. It adapts well to change. Best when requirements are uncertain or evolving, and for small, closely collaborating teams.\n\n'
             'Comparison: waterfall is plan-driven and agile is change-driven. They differ on documentation, customer involvement, how change is handled and when working software is delivered.',
             'Waterfall 3 marks, agile 3 marks, comparison 2 marks, when each is appropriate 2 marks.', 'medium'),
            (6, 'Explain the levels of software testing.', 8,
             'UNIT TESTING: developers test individual functions or classes in isolation. INTEGRATION TESTING: checks that modules work correctly together and across interfaces. SYSTEM TESTING: tests the complete system against the requirements, including non-functional ones such as performance and security. ACCEPTANCE TESTING: the customer or users confirm the system meets their needs (alpha and beta testing). REGRESSION TESTING: re-running tests after a change to make sure nothing else broke.',
             '2 marks per level (1 for the name, 1 for what or who is involved), for four levels.', 'medium'),
        ],
        'scenario': [
            {
                'topic': 2, 'title': 'Hospital appointment system',
                'case': 'A hospital wants a system that lets patients book, reschedule and cancel appointments online, lets doctors view their daily schedules, and sends SMS reminders. The hospital expects its requirements to change as staff see early versions.',
                'parts': [
                    ('State two functional and two non-functional requirements for the system.', 4,
                     'FUNCTIONAL: patients can book, reschedule or cancel an appointment; doctors can view their daily schedule; the system sends SMS reminders. NON-FUNCTIONAL: patient data must be protected and accessible only to authorised users (security); the booking page should load in under 3 seconds (performance); the system should be available around the clock or be easy to use on a phone (availability, usability).',
                     '1 mark for each valid requirement, with two functional and two non-functional.'),
                    ('Recommend a software process model for this project and justify your choice.', 4,
                     'An agile, iterative process such as Scrum. Requirements are expected to change, and hospital staff can give feedback on early increments (for example, deliver booking first and reminders second). Working software is delivered early, and changes are cheaper than in waterfall. The risk is that it needs staff to be available for regular feedback.',
                     '1 mark for a suitable model and 3 marks for the justification.'),
                    ('Outline a test plan covering unit, integration and acceptance testing.', 4,
                     'UNIT: test functions such as checking slot availability and preventing double booking. INTEGRATION: test that the booking module, database and SMS gateway work together. SYSTEM (optional): load-test many users booking at once. ACCEPTANCE: hospital staff and sample patients run real scenarios (book, cancel, receive SMS). REGRESSION: re-run tests after every change.',
                     '1 mark each for unit, integration and acceptance testing with specific examples, and 1 mark for a sensible overall plan.'),
                ],
            },
        ],
    },
}
