# Common interview questions for each skill, plus general questions for everyone.

GENERAL_QUESTIONS = [
    "Tell me about yourself and why you are interested in this role.",
    "Describe a project you are proud of. What was your part in it?",
    "Tell me about a time you got stuck. How did you get unstuck?",
    "How do you learn a new technology quickly?",
    "Tell me about a mistake you made and what you learned from it.",
    "Where do you want to be in two or three years?",
]

QUESTIONS = {
    # Programming languages
    "Python": [
        "What is the difference between a list and a tuple, and when would you use each?",
        "How do decorators work in Python? Can you write a simple one?",
        "How does Python manage memory, and what is the GIL?",
    ],
    "Java": [
        "What is the difference between an interface and an abstract class?",
        "How does garbage collection work in Java?",
        "What is the difference between == and .equals()?",
    ],
    "JavaScript": [
        "Explain closures with an example.",
        "What is the difference between var, let and const?",
        "How does the event loop work, and what are promises?",
    ],
    "TypeScript": [
        "What are the benefits of TypeScript over plain JavaScript?",
        "What is the difference between an interface and a type alias?",
        "What do generics let you do? Give an example.",
    ],
    "C": [
        "What is a pointer, and what is a dangling pointer?",
        "What is the difference between stack and heap memory?",
        "How do malloc and free work, and what is a memory leak?",
    ],
    "C++": [
        "What is the difference between a pointer and a reference?",
        "What is RAII, and how do smart pointers help?",
        "What is the difference between a virtual and a pure virtual function?",
    ],
    "C#": [
        "What is the difference between a class and a struct in C#?",
        "How do async and await work?",
        "What is LINQ, and when would you use it?",
    ],
    "PHP": [
        "What is the difference between include and require?",
        "How do you protect a PHP application against SQL injection?",
        "How do sessions work in PHP?",
    ],
    "Ruby": [
        "What are blocks, procs and lambdas?",
        "What is the difference between a module and a class?",
        "What does 'convention over configuration' mean?",
    ],
    "Kotlin": [
        "How does Kotlin handle null safety?",
        "What is a data class, and why is it useful?",
        "What are coroutines used for?",
    ],
    "Swift": [
        "What is the difference between a struct and a class in Swift?",
        "What are optionals, and how do you unwrap them safely?",
        "What is ARC (automatic reference counting)?",
    ],
    "SQL": [
        "What is the difference between INNER JOIN and LEFT JOIN?",
        "What is an index, and when can it slow things down?",
        "Explain GROUP BY and HAVING with an example.",
    ],
    "HTML": [
        "What is semantic HTML, and why does it matter?",
        "What is the difference between block and inline elements?",
        "How do you make a web page accessible?",
    ],
    "CSS": [
        "Explain the CSS box model.",
        "What is the difference between Flexbox and Grid?",
        "How does CSS specificity decide which rule wins?",
    ],
    # Frameworks and libraries
    "Flask": [
        "How does routing work in Flask?",
        "What are blueprints, and why would you use them?",
        "How do you handle user sessions and protect forms in Flask?",
    ],
    "Django": [
        "Explain the Django MVT pattern.",
        "What is the Django ORM, and how do migrations work?",
        "How does Django protect against attacks such as CSRF?",
    ],
    "React": [
        "What is the virtual DOM?",
        "What is the difference between state and props?",
        "When would you use useEffect, and what are its common pitfalls?",
    ],
    "Angular": [
        "What is dependency injection in Angular?",
        "What is the difference between a component and a directive?",
        "How do observables differ from promises?",
    ],
    "Node.js": [
        "How does Node.js handle many requests with a single thread?",
        "What is middleware in Express?",
        "How do you handle errors in asynchronous code?",
    ],
    "Spring Boot": [
        "What does Spring Boot's auto-configuration do?",
        "What is dependency injection in Spring?",
        "How do you build a REST controller in Spring Boot?",
    ],
    "Pandas": [
        "What is the difference between a Series and a DataFrame?",
        "How do you handle missing values in a DataFrame?",
        "When would you use groupby, and when would you use merge?",
    ],
    "NumPy": [
        "Why are NumPy arrays faster than Python lists?",
        "What is broadcasting?",
        "What is the difference between a view and a copy of an array?",
    ],
    "Scikit-learn": [
        "Why do we split data into training and test sets?",
        "What is cross-validation?",
        "How would you build a pipeline with preprocessing and a model?",
    ],
    "TensorFlow": [
        "What is a tensor?",
        "What is the difference between training and inference?",
        "How would you prevent overfitting in a neural network?",
    ],
    "PyTorch": [
        "How does autograd work in PyTorch?",
        "What is the difference between a Dataset and a DataLoader?",
        "Walk me through a basic training loop.",
    ],
    "spaCy": [
        "What is tokenization, and how does spaCy do it?",
        "What is named entity recognition?",
        "What does a spaCy pipeline contain?",
    ],
    # Databases
    "MySQL": [
        "What is the difference between InnoDB and MyISAM?",
        "How would you find and fix a slow query?",
        "What is a transaction, and what do the ACID properties mean?",
    ],
    "PostgreSQL": [
        "How does PostgreSQL differ from MySQL?",
        "What are CTEs and window functions?",
        "What is MVCC?",
    ],
    "MongoDB": [
        "When would you choose MongoDB over a relational database?",
        "What is the aggregation pipeline?",
        "How does indexing work in MongoDB?",
    ],
    "SQLite": [
        "When is SQLite a good choice, and when is it not?",
        "How does SQLite store its data?",
        "What are SQLite's limits with many writers at once?",
    ],
    "Oracle": [
        "What is PL/SQL, and when would you use it?",
        "What is the difference between a view and a materialized view?",
        "What are tablespaces?",
    ],
    # Tools and cloud
    "Git": [
        "What is the difference between merge and rebase?",
        "How do you resolve a merge conflict?",
        "What does git stash do, and when is it useful?",
    ],
    "GitHub": [
        "What is a pull request, and what makes a good one?",
        "How do you collaborate using forks and branches?",
        "What is GitHub Actions used for?",
    ],
    "Docker": [
        "What is the difference between an image and a container?",
        "What does a Dockerfile do?",
        "How do you keep data when a container is removed?",
    ],
    "Linux": [
        "How do file permissions work, and what does chmod do?",
        "How do you find which process is using a port or a lot of memory?",
        "What does grep do? Give an example.",
    ],
    "AWS": [
        "What is the difference between EC2 and Lambda?",
        "What is S3 used for?",
        "What is an IAM role?",
    ],
    "Azure": [
        "What is an Azure resource group?",
        "What is the difference between Azure virtual machines and App Service?",
        "What is Azure Active Directory (now Microsoft Entra ID) used for?",
    ],
    "Excel": [
        "What is the difference between VLOOKUP and INDEX-MATCH?",
        "How do you build a pivot table, and when is it useful?",
        "How do you clean messy data in Excel?",
    ],
    "Power BI": [
        "What is the difference between a measure and a calculated column?",
        "What is DAX?",
        "How do you design a dashboard for a non-technical audience?",
    ],
    "Tableau": [
        "What is the difference between a dimension and a measure?",
        "What is a calculated field?",
        "How do you choose the right chart for your data?",
    ],
    "Jira": [
        "How do you use Jira to track a sprint?",
        "What is the difference between an epic, a story and a task?",
        "How do you write a good ticket?",
    ],
    "VS Code": [
        "How do you set up a debugger and breakpoints in VS Code?",
        "How do you keep code style consistent with formatters and linters?",
        "What is the difference between user settings and workspace settings?",
    ],
    "Selenium": [
        "What locators does Selenium offer, and which do you prefer?",
        "How do you handle dynamic elements and waits?",
        "What is the Page Object Model?",
    ],
    "Kubernetes": [
        "What is a pod?",
        "What is the difference between a Deployment and a Service?",
        "What does Kubernetes do when a container crashes?",
    ],
    # Concepts
    "Machine Learning": [
        "Explain overfitting and how to prevent it.",
        "What is the difference between supervised and unsupervised learning?",
        "How do you choose an evaluation metric?",
    ],
    "Deep Learning": [
        "What is backpropagation?",
        "What are activation functions, and why do we need them?",
        "When would you use a CNN, and when an RNN or a transformer?",
    ],
    "NLP": [
        "What is the difference between stemming and lemmatization?",
        "What is TF-IDF?",
        "What are word embeddings?",
    ],
    "Data Analysis": [
        "How do you approach a dataset you have never seen before?",
        "How do you handle outliers and missing values?",
        "Tell me about an insight you found in data and how you shared it.",
    ],
    "Data Science": [
        "Describe the steps of a data science project, from the question to deployment.",
        "How do you explain a model's results to non-technical people?",
        "What is the bias-variance tradeoff?",
    ],
    "REST API": [
        "What are the main HTTP methods, and what does each do?",
        "What makes an API RESTful?",
        "How would you handle authentication and errors in an API?",
    ],
    "OOP": [
        "Explain the four pillars of object-oriented programming.",
        "What is the difference between inheritance and composition?",
        "What is polymorphism? Give an example.",
    ],
    "Agile": [
        "What happens in a sprint, from planning to retrospective?",
        "What is the difference between Scrum and Kanban?",
        "How do you handle requirements that change midway?",
    ],
    "Testing": [
        "What is the difference between unit, integration and end-to-end tests?",
        "What makes a test good?",
        "How do you decide what to test?",
    ],
    # Soft skills
    "Communication": [
        "Tell me about a time you explained something technical to a non-technical person.",
        "How do you handle a disagreement with a teammate?",
        "How do you check that your message was understood?",
    ],
    "Teamwork": [
        "Tell me about a time you worked in a team and something went wrong.",
        "What do you do when a teammate is not contributing?",
        "What role do you usually take in a team?",
    ],
    "Leadership": [
        "Tell me about a time you led a project or a group.",
        "How do you motivate people who are struggling?",
        "How do you give difficult feedback?",
    ],
    "Problem Solving": [
        "Tell me about the hardest bug or problem you have solved.",
        "How do you approach a problem you have never seen before?",
        "How do you decide when to ask for help?",
    ],
}