# Common interview questions for each skill, each with a model answer,
# plus general questions for everyone. Each item is (question, answer).
# The answers are examples to learn from: adapt them to your own experience.

GENERAL_QUESTIONS = [
    (
        "Tell me about yourself and why you are interested in this role.",
        "Keep it to about a minute: who you are now (your studies or current work), one or two highlights such as a project or skill that fits the role, and why this role and company interest you. Do not read your resume aloud.",
    ),
    (
        "Describe a project you are proud of. What was your part in it?",
        "Pick one real project. Say the problem it solved, what you personally built, the tools you used, one difficulty you overcame and the result, ideally with a number, such as how many people used it.",
    ),
    (
        "Tell me about a time you got stuck. How did you get unstuck?",
        "Use the STAR method: Situation, Task, Action, Result. Show your process: you read the error, searched, simplified the problem, asked for help at the right moment, and what you learned.",
    ),
    (
        "How do you learn a new technology quickly?",
        "Describe a repeatable method: read the official documentation for the basics, build a small project, break it and fix it, then read other people's code. Give a real example, such as how you learned Flask or SQL.",
    ),
    (
        "Tell me about a mistake you made and what you learned from it.",
        "Choose a real but modest mistake, own it without blaming others, explain how you fixed it, and say what you do differently now, such as adding a check or asking for a review earlier.",
    ),
    (
        "Where do you want to be in two or three years?",
        "Be honest and show ambition that fits the role: becoming a strong developer in this area, taking on more responsibility and learning from the team. Avoid naming a different job or company.",
    ),
]

QUESTIONS = {
    "Python": [
        (
            "What is the difference between a list and a tuple, and when would you use each?",
            "A list is mutable, so you can add, remove and change items; a tuple is immutable. Use a list for a collection that changes, and a tuple for fixed data such as coordinates. Tuples can be dictionary keys because they are hashable when their items are.",
        ),
        (
            "How do decorators work in Python? Can you write a simple one?",
            "A decorator is a function that takes another function and returns a new one that adds behaviour around it. Example: def timer(fn): def wrapper(*a, **k): start = time.time(); result = fn(*a, **k); print(time.time() - start); return result; return wrapper. You apply it with @timer above a function.",
        ),
        (
            "How does Python manage memory, and what is the GIL?",
            "Python uses reference counting plus a garbage collector that clears reference cycles. The GIL (Global Interpreter Lock) lets only one thread run Python bytecode at a time in standard CPython, so threads do not speed up CPU-heavy code. Use multiprocessing for that, and threads or asyncio for waiting on input and output.",
        ),
    ],
    "Java": [
        (
            "What is the difference between an interface and an abstract class?",
            "An interface defines a contract of methods that a class promises to implement, and a class can implement many interfaces. An abstract class can hold state and shared code, but a class can extend only one. Use an interface for a capability and an abstract class for a common base with shared behaviour.",
        ),
        (
            "How does garbage collection work in Java?",
            "The JVM automatically frees objects that can no longer be reached from the running program. Memory is split into generations: new objects start in the young generation and survivors move to the old generation. You do not free memory yourself, but you can still leak it by holding on to references you no longer need.",
        ),
        (
            "What is the difference between == and .equals()?",
            "For objects, == compares references (whether both variables point to the same object), while for primitives it compares values. .equals() compares content when a class overrides it, as String does. So compare strings with .equals(), and override equals and hashCode together in your own classes.",
        ),
    ],
    "JavaScript": [
        (
            "Explain closures with an example.",
            "A closure is a function that remembers the variables of the place where it was created, even after the outer function has finished. Example: function counter() { let n = 0; return () => ++n; } const next = counter(); calling next() gives 1, then 2, because the inner function keeps access to n.",
        ),
        (
            "What is the difference between var, let and const?",
            "var is function-scoped and hoisted, which causes surprises. let and const are block-scoped. Use const by default for values you do not reassign, let when you must reassign, and avoid var in modern code.",
        ),
        (
            "How does the event loop work, and what are promises?",
            "JavaScript runs one task at a time on a single thread. Slow work such as network calls happens outside, and its callbacks wait in queues; the event loop moves them onto the call stack when it is empty, and promise callbacks run before timers. A promise represents a future result, and you can chain .then() or use async and await.",
        ),
    ],
    "TypeScript": [
        (
            "What are the benefits of TypeScript over plain JavaScript?",
            "TypeScript adds static types to JavaScript, so many mistakes are caught while you write code instead of at runtime. It also gives better autocomplete, safer refactoring and self-documenting code, and it compiles to plain JavaScript.",
        ),
        (
            "What is the difference between an interface and a type alias?",
            "Both describe the shape of data. Interfaces can be extended, and can be merged by declaring them again, so they suit object shapes and class contracts. Type aliases are more flexible because they can also name unions, tuples and primitives. For plain objects either works, so follow your team's convention.",
        ),
        (
            "What do generics let you do? Give an example.",
            "Generics let you write code that works with many types while keeping type safety. For example, function first<T>(items: T[]): T { return items[0]; } returns a string when given strings and a number when given numbers, without losing the type.",
        ),
    ],
    "C": [
        (
            "What is a pointer, and what is a dangling pointer?",
            "A pointer is a variable that stores a memory address. A dangling pointer points to memory that has already been freed or has gone out of scope, so using it is undefined behaviour. Setting a pointer to NULL after freeing it helps avoid this.",
        ),
        (
            "What is the difference between stack and heap memory?",
            "The stack stores local variables and function calls; it is fast and cleaned up automatically when a function returns, but it is small. The heap is for memory you request at runtime with malloc; it is much larger, but you must free it yourself.",
        ),
        (
            "How do malloc and free work, and what is a memory leak?",
            "malloc reserves a block of heap memory and returns a pointer to it, and free gives it back. A memory leak happens when you allocate memory and then lose the pointer or forget to free it, so the program slowly uses more and more memory. Tools such as Valgrind help find leaks.",
        ),
    ],
    "C++": [
        (
            "What is the difference between a pointer and a reference?",
            "A reference is an alias for an existing object: it must be initialised, cannot be null and cannot be reassigned. A pointer holds an address, can be null and can be changed to point elsewhere. Use references for parameters that must exist, and pointers when 'no object' is a valid option.",
        ),
        (
            "What is RAII, and how do smart pointers help?",
            "RAII (Resource Acquisition Is Initialization) ties a resource such as memory, a file or a lock to an object's lifetime: it is acquired in the constructor and released in the destructor. Smart pointers such as unique_ptr and shared_ptr use it to free memory automatically, even when exceptions happen.",
        ),
        (
            "What is the difference between a virtual and a pure virtual function?",
            "A virtual function can be overridden in derived classes, and the version that runs is chosen at runtime from the real object type. A pure virtual function (declared with = 0) has no implementation in the base class and makes the class abstract, so every concrete derived class must implement it.",
        ),
    ],
    "C#": [
        (
            "What is the difference between a class and a struct in C#?",
            "A class is a reference type, stored on the heap and shared by reference. A struct is a value type that is copied by value and suits small, simple data. Classes support inheritance, structs do not. Choose a struct only for small, immutable data.",
        ),
        (
            "How do async and await work?",
            "async marks a method that can pause, and await waits for a task to finish without blocking the thread, so the program stays responsive during slow work such as web requests or file access. The method returns a Task, and the compiler turns the code into a state machine.",
        ),
        (
            "What is LINQ, and when would you use it?",
            "LINQ (Language Integrated Query) lets you query collections, databases and XML with one consistent syntax, such as people.Where(p => p.Age > 18).OrderBy(p => p.Name).Select(p => p.Name). It makes filtering, sorting and grouping short and readable.",
        ),
    ],
    "PHP": [
        (
            "What is the difference between include and require?",
            "Both insert another file. If the file is missing, include gives a warning and the script continues, while require causes a fatal error and stops. Use require for files the page cannot work without, and the _once versions to avoid loading a file twice.",
        ),
        (
            "How do you protect a PHP application against SQL injection?",
            "Never put user input directly into a query string. Use prepared statements with bound parameters (PDO or mysqli), validate input, and give the database account only the permissions it needs.",
        ),
        (
            "How do sessions work in PHP?",
            "A session keeps data on the server and gives the browser a session ID in a cookie. You call session_start() on each page, then read and write $_SESSION. Regenerate the ID after login and use HTTPS to protect against session hijacking.",
        ),
    ],
    "Ruby": [
        (
            "What are blocks, procs and lambdas?",
            "A block is an anonymous chunk of code passed to a method, such as each do |x| ... end. A proc is a block saved in an object. A lambda is a stricter proc: it checks the number of arguments, and return exits only the lambda, while a proc's return leaves the surrounding method.",
        ),
        (
            "What is the difference between a module and a class?",
            "A class can be instantiated and can inherit from one parent. A module cannot be instantiated; it groups methods and constants and is used as a namespace, or mixed into classes with include or extend to share behaviour.",
        ),
        (
            "What does 'convention over configuration' mean?",
            "Frameworks such as Rails assume sensible defaults, for example a User model maps to a users table, so you only write configuration when you want something different. It reduces boilerplate and makes projects look familiar to every developer.",
        ),
    ],
    "Kotlin": [
        (
            "How does Kotlin handle null safety?",
            "Types are non-null by default, and a type that can be null is marked with ?, such as String?. The compiler forces you to handle it with safe calls (?.), the Elvis operator (?:) or explicit checks, which prevents most null pointer errors.",
        ),
        (
            "What is a data class, and why is it useful?",
            "A data class is declared with the data keyword and automatically gets equals, hashCode, toString, copy and component functions. It is ideal for classes whose main job is to hold data, such as a User with a name and an email.",
        ),
        (
            "What are coroutines used for?",
            "Coroutines are lightweight, suspendable functions for asynchronous work such as network calls or database access. They let you write code that reads in order without blocking threads, and they are far cheaper than threads.",
        ),
    ],
    "Swift": [
        (
            "What is the difference between a struct and a class in Swift?",
            "Structs are value types and are copied when assigned, while classes are reference types shared between variables. Classes support inheritance and deinitializers. Swift favours structs for simple data and uses classes when you need shared state or inheritance.",
        ),
        (
            "What are optionals, and how do you unwrap them safely?",
            "An optional is a variable that may hold a value or nil, written like Int?. Unwrap it safely with if let or guard let, optional chaining (?.) or a default value with ??. Avoid force unwrapping (!) because it crashes when the value is nil.",
        ),
        (
            "What is ARC (automatic reference counting)?",
            "ARC (Automatic Reference Counting) counts the strong references to each class instance and frees the instance when the count reaches zero. Reference cycles between objects keep them alive, so you break them with weak or unowned references.",
        ),
    ],
    "SQL": [
        (
            "What is the difference between INNER JOIN and LEFT JOIN?",
            "INNER JOIN returns only the rows that have a match in both tables. LEFT JOIN returns every row from the left table and fills the right table's columns with NULL when there is no match. Use LEFT JOIN to find things such as customers with no orders.",
        ),
        (
            "What is an index, and when can it slow things down?",
            "An index is a separate sorted structure (often a B-tree) that lets the database find rows without scanning the whole table, which speeds up lookups, joins and sorting. It slows down inserts, updates and deletes and uses extra space, so index the columns you filter and join on, not everything.",
        ),
        (
            "Explain GROUP BY and HAVING with an example.",
            "GROUP BY collapses rows into groups so you can use aggregates such as COUNT or SUM for each group. HAVING filters those groups after aggregation, while WHERE filters rows before it. Example: SELECT department, COUNT(*) FROM staff GROUP BY department HAVING COUNT(*) > 5.",
        ),
    ],
    "HTML": [
        (
            "What is semantic HTML, and why does it matter?",
            "Semantic HTML uses elements that describe their meaning, such as header, nav, main, article and footer, instead of generic divs. It helps screen readers, search engines and other developers understand the page, and it improves accessibility and SEO.",
        ),
        (
            "What is the difference between block and inline elements?",
            "Block elements such as div, p and h1 start on a new line and take the full width available. Inline elements such as span, a and strong stay within the flow of the text and take only the width they need, and you cannot set their width and height in the usual way.",
        ),
        (
            "How do you make a web page accessible?",
            "Use semantic elements, add alt text to images, label every form field, keep a logical heading order, make everything usable with the keyboard, keep enough colour contrast, and use ARIA attributes only when HTML alone is not enough.",
        ),
    ],
    "CSS": [
        (
            "Explain the CSS box model.",
            "Every element is a box made of content, padding, border and margin, from the inside out. By default width applies to the content only. Setting box-sizing: border-box makes the width include padding and border, which is easier to work with.",
        ),
        (
            "What is the difference between Flexbox and Grid?",
            "Flexbox lays items out in one direction, a row or a column, and is great for toolbars, menus and aligning items. Grid handles two dimensions, rows and columns together, and suits whole page layouts and card grids. They are often used together.",
        ),
        (
            "How does CSS specificity decide which rule wins?",
            "When rules conflict, the more specific selector wins: inline styles beat IDs, IDs beat classes and attributes, and classes beat element selectors. If specificity is equal, the later rule wins. !important overrides all of this, so use it rarely.",
        ),
    ],
    "Flask": [
        (
            "How does routing work in Flask?",
            "You attach a URL to a Python function with the @app.route('/path') decorator. Flask matches the request URL and method to the function, can capture parts of the URL such as /user/<int:id>, and the function returns the response.",
        ),
        (
            "What are blueprints, and why would you use them?",
            "A blueprint groups related routes, templates and static files into a reusable module that you register on the app. Blueprints keep a large application organised, for example with separate ones for authentication and admin.",
        ),
        (
            "How do you handle user sessions and protect forms in Flask?",
            "Flask keeps session data in a cookie signed with the SECRET_KEY, so users cannot change it. Hash passwords with werkzeug.security, protect forms with CSRF tokens (for example with Flask-WTF), validate input on the server and check the login on protected routes.",
        ),
    ],
    "Django": [
        (
            "Explain the Django MVT pattern.",
            "Django separates the Model (data and database), the View (the Python logic that handles a request) and the Template (the HTML). A URL configuration sends each request to a view, which uses models to get data and renders a template.",
        ),
        (
            "What is the Django ORM, and how do migrations work?",
            "The ORM lets you define database tables as Python classes and query them with Python instead of SQL. When you change a model, makemigrations writes a migration file that describes the change, and migrate applies it to the database.",
        ),
        (
            "How does Django protect against attacks such as CSRF?",
            "Django includes CSRF protection for forms through the csrf_token tag and middleware, escapes template output to prevent XSS, uses parameterised queries in the ORM against SQL injection, and hashes passwords by default.",
        ),
    ],
    "React": [
        (
            "What is the virtual DOM?",
            "The virtual DOM is a lightweight copy of the page kept in memory. When state changes, React builds a new virtual tree, compares it with the old one (diffing) and updates only the parts of the real DOM that changed, which is faster than redrawing everything.",
        ),
        (
            "What is the difference between state and props?",
            "Props are inputs passed into a component by its parent, and they are read-only. State is data that a component owns and can change, usually with useState, and changing it makes the component render again.",
        ),
        (
            "When would you use useEffect, and what are its common pitfalls?",
            "useEffect runs side effects after rendering, such as fetching data, subscriptions or timers. Common pitfalls are a missing or wrong dependency array, which causes stale values or infinite loops, and forgetting to return a cleanup function.",
        ),
    ],
    "Angular": [
        (
            "What is dependency injection in Angular?",
            "With dependency injection, a class asks for the services it needs in its constructor, and Angular creates and supplies them. It makes code easier to test and reuse, because you can swap a real service for a fake one.",
        ),
        (
            "What is the difference between a component and a directive?",
            "A component is a directive with a template: it controls a piece of the screen. Directives without templates change existing elements. Attribute directives such as ngClass change appearance or behaviour, and structural directives such as *ngIf add or remove elements.",
        ),
        (
            "How do observables differ from promises?",
            "A promise delivers one value once and cannot be cancelled. An observable can deliver many values over time, can be cancelled by unsubscribing and has operators to transform streams, which suits events and HTTP streams in Angular.",
        ),
    ],
    "Node.js": [
        (
            "How does Node.js handle many requests with a single thread?",
            "Node.js runs JavaScript on one thread with a non-blocking, event-driven model. Slow operations such as network and file access are handed to the system and their callbacks run when they finish, so one thread can serve many requests. CPU-heavy work should go to worker threads.",
        ),
        (
            "What is middleware in Express?",
            "Middleware functions run in order between the request and the final handler. Each receives the request, the response and next(); it can change them, end the response or call next(). Examples are logging, authentication and body parsing.",
        ),
        (
            "How do you handle errors in asynchronous code?",
            "With async and await, wrap awaited calls in try and catch, and with promises add .catch(). Never ignore rejected promises. In Express, pass errors to next(err) and use one central error-handling middleware.",
        ),
    ],
    "Spring Boot": [
        (
            "What does Spring Boot's auto-configuration do?",
            "Spring Boot looks at the libraries on your classpath and configures sensible defaults automatically. For example, with the web starter it sets up an embedded server and Spring MVC. You override only what you need in the application properties.",
        ),
        (
            "What is dependency injection in Spring?",
            "Spring creates and manages objects (beans) and injects them where they are needed, usually through constructors. This keeps classes loosely coupled and easy to test.",
        ),
        (
            "How do you build a REST controller in Spring Boot?",
            "Create a class annotated with @RestController, add methods with @GetMapping, @PostMapping and so on, take input with @PathVariable, @RequestParam or @RequestBody, and return objects, which Spring converts to JSON.",
        ),
    ],
    "Pandas": [
        (
            "What is the difference between a Series and a DataFrame?",
            "A Series is a one-dimensional labelled array, like a single column. A DataFrame is a two-dimensional table of rows and columns, where each column is a Series.",
        ),
        (
            "How do you handle missing values in a DataFrame?",
            "Find them with isna() or info(), then decide: drop rows or columns with dropna(), fill with fillna() using a constant, the mean, the median or the previous value, or keep them if the gap itself carries meaning. The choice depends on how much is missing and why.",
        ),
        (
            "When would you use groupby, and when would you use merge?",
            "Use groupby to split data into groups and summarise each one, such as total sales per region. Use merge to join two DataFrames on a key column, like a SQL join, for example adding customer details to an orders table.",
        ),
    ],
    "NumPy": [
        (
            "Why are NumPy arrays faster than Python lists?",
            "NumPy arrays store values of one type in a continuous block of memory and run operations in compiled C code, which is much faster than looping over Python lists that hold separate objects. Vectorised operations avoid slow Python loops.",
        ),
        (
            "What is broadcasting?",
            "Broadcasting lets NumPy do arithmetic on arrays of different shapes by stretching the smaller one to match, for example adding one number or one row to every row of a matrix, without copying the data.",
        ),
        (
            "What is the difference between a view and a copy of an array?",
            "A view shares memory with the original array, so changing one changes the other; basic slicing gives a view. A copy has its own memory. Use .copy() when you want an independent array.",
        ),
    ],
    "Scikit-learn": [
        (
            "Why do we split data into training and test sets?",
            "A model can memorise its training data. Testing on separate data it has never seen gives an honest estimate of how it will perform on new data and reveals overfitting. A common split is 80 percent for training and 20 percent for testing.",
        ),
        (
            "What is cross-validation?",
            "Cross-validation splits the data into k parts, trains on k-1 of them and tests on the remaining part, repeating so that every part is used for testing once, then averages the scores. It gives a more reliable estimate than a single split.",
        ),
        (
            "How would you build a pipeline with preprocessing and a model?",
            "A Pipeline chains steps, such as a scaler or encoder followed by a model, so they run together and in the right order. It prevents data leakage because preprocessing is fitted only on the training data, and it keeps the code tidy and reusable.",
        ),
    ],
    "TensorFlow": [
        (
            "What is a tensor?",
            "A tensor is a multi-dimensional array of numbers, the basic data structure in TensorFlow. A scalar is a 0-D tensor, a vector is 1-D, a matrix is 2-D, and images or batches of data have more dimensions.",
        ),
        (
            "What is the difference between training and inference?",
            "Training adjusts the model's weights using data and a loss function, which is slow and needs labelled data. Inference uses the trained model to make predictions on new data. It is much faster and does not update the weights.",
        ),
        (
            "How would you prevent overfitting in a neural network?",
            "Use more data or data augmentation, add dropout or regularisation, make the model smaller, stop early when the validation loss stops improving, and always watch the gap between training and validation accuracy.",
        ),
    ],
    "PyTorch": [
        (
            "How does autograd work in PyTorch?",
            "Autograd records the operations done on tensors that have requires_grad=True and builds a graph. Calling loss.backward() walks the graph backwards to compute the gradients automatically, and the optimizer uses them to update the weights.",
        ),
        (
            "What is the difference between a Dataset and a DataLoader?",
            "A Dataset defines how to get one sample and how many samples there are. A DataLoader wraps a Dataset to produce batches, shuffle the data and load it in parallel.",
        ),
        (
            "Walk me through a basic training loop.",
            "For each epoch and each batch: move the data to the device, zero the gradients, run the forward pass, compute the loss, call loss.backward() and then optimizer.step(). Evaluate on validation data with the model in eval mode and with gradients turned off.",
        ),
    ],
    "spaCy": [
        (
            "What is tokenization, and how does spaCy do it?",
            "Tokenization splits text into units such as words, numbers and punctuation. spaCy uses rules and exceptions, so 'don't' becomes 'do' and 'n't' and punctuation is split sensibly. Each token has attributes such as its text, lemma and part of speech.",
        ),
        (
            "What is named entity recognition?",
            "Named entity recognition finds and labels real-world names in text, such as people, organisations, places, dates and money amounts. In spaCy you read them from doc.ents.",
        ),
        (
            "What does a spaCy pipeline contain?",
            "A spaCy pipeline is a series of components that process a text in order, such as the tokenizer, tagger, parser, lemmatizer and named entity recognizer. Calling nlp(text) runs them and returns a Doc.",
        ),
    ],
    "MySQL": [
        (
            "What is the difference between InnoDB and MyISAM?",
            "InnoDB is the default engine: it supports transactions, foreign keys, row-level locking and crash recovery. MyISAM has none of those and locks whole tables, so InnoDB is the right choice for almost every modern application.",
        ),
        (
            "How would you find and fix a slow query?",
            "Use EXPLAIN to see how the query runs and whether it scans the whole table, check that the filtered and joined columns have suitable indexes, select only the columns you need, avoid functions on indexed columns in WHERE, and use the slow query log to find the worst offenders.",
        ),
        (
            "What is a transaction, and what do the ACID properties mean?",
            "A transaction groups statements so that they all succeed or all fail. ACID stands for Atomicity (all or nothing), Consistency (the rules stay valid), Isolation (concurrent transactions do not interfere) and Durability (committed data survives a crash).",
        ),
    ],
    "PostgreSQL": [
        (
            "How does PostgreSQL differ from MySQL?",
            "Both are relational databases. PostgreSQL has a richer feature set, such as advanced data types (JSONB, arrays), strong standards compliance, window functions and extensions, while MySQL is often simpler to set up and very popular for web apps. Both work well, so the choice depends on the project's needs.",
        ),
        (
            "What are CTEs and window functions?",
            "A CTE (a WITH clause) is a named temporary result that makes a complex query readable. A window function, such as ROW_NUMBER() or SUM() OVER (PARTITION BY ...), calculates across related rows without collapsing them the way GROUP BY does.",
        ),
        (
            "What is MVCC?",
            "Multi-Version Concurrency Control keeps several versions of a row, so readers do not block writers and writers do not block readers. Each transaction sees a consistent snapshot of the data.",
        ),
    ],
    "MongoDB": [
        (
            "When would you choose MongoDB over a relational database?",
            "Choose MongoDB when your data is shaped like documents and varies between records, when the schema changes often, or when you need to scale horizontally. Choose a relational database when you have many relationships and need complex joins and strict transactions.",
        ),
        (
            "What is the aggregation pipeline?",
            "The aggregation pipeline passes documents through stages such as $match, $group, $sort and $project, each stage feeding the next. It is MongoDB's way of filtering, grouping and calculating, similar to SQL's GROUP BY.",
        ),
        (
            "How does indexing work in MongoDB?",
            "Indexes let MongoDB find documents without scanning the whole collection. You can index single fields, several fields (compound) and text, and use explain() to check a query. Too many indexes slow down writes.",
        ),
    ],
    "SQLite": [
        (
            "When is SQLite a good choice, and when is it not?",
            "SQLite is a serverless database stored in a single file, ideal for small apps, mobile apps, prototypes and testing, with no setup. It is a poor fit for many concurrent writers or very large, heavily used web applications.",
        ),
        (
            "How does SQLite store its data?",
            "The whole database lives in one cross-platform file, organised in fixed-size pages and B-trees for tables and indexes. It uses dynamic typing, so a column's declared type is only a hint.",
        ),
        (
            "What are SQLite's limits with many writers at once?",
            "SQLite allows many readers but only one writer at a time, because it locks the database file while writing. Heavy simultaneous writing causes waiting or 'database is locked' errors. WAL mode improves this but does not remove the limit.",
        ),
    ],
    "Oracle": [
        (
            "What is PL/SQL, and when would you use it?",
            "PL/SQL is Oracle's procedural extension of SQL, with variables, loops, conditions and exception handling. You use it for stored procedures, functions, packages and triggers that keep business logic inside the database.",
        ),
        (
            "What is the difference between a view and a materialized view?",
            "A view is a saved query that runs every time you use it and stores no data. A materialized view stores the query's result physically and is refreshed on a schedule or on demand, which makes expensive queries much faster to read but possibly slightly out of date.",
        ),
        (
            "What are tablespaces?",
            "A tablespace is a logical storage unit that groups the data files where database objects such as tables and indexes are kept. It lets administrators control where data is stored and manage space.",
        ),
    ],
    "Git": [
        (
            "What is the difference between merge and rebase?",
            "Merge joins two branches with a merge commit and keeps the real history. Rebase replays your commits on top of another branch, which gives a straight, cleaner history but rewrites commits. Do not rebase branches that other people already use.",
        ),
        (
            "How do you resolve a merge conflict?",
            "Git marks the conflicting parts inside the file. Open it, decide which changes to keep, remove the markers, then git add the file and finish with git commit (or git rebase --continue). Run the tests afterwards.",
        ),
        (
            "What does git stash do, and when is it useful?",
            "git stash saves your uncommitted changes and gives you a clean working directory, so you can switch branches or pull quickly. You bring the changes back with git stash pop.",
        ),
    ],
    "GitHub": [
        (
            "What is a pull request, and what makes a good one?",
            "A pull request asks to merge your branch into another and lets teammates review and discuss the changes. A good one is small, has a clear title and a description of what and why, links the issue, includes tests and passes the automated checks.",
        ),
        (
            "How do you collaborate using forks and branches?",
            "Fork the repository to get your own copy, create a branch for each change, commit and push it, then open a pull request to the original repository. Keep your fork updated from the upstream repository.",
        ),
        (
            "What is GitHub Actions used for?",
            "GitHub Actions runs automated workflows when events happen, such as a push or a pull request. It is used for running tests, building, linting and deploying, and it is configured in YAML files in .github/workflows.",
        ),
    ],
    "Docker": [
        (
            "What is the difference between an image and a container?",
            "An image is a read-only template that contains the app, its libraries and its settings. A container is a running instance of an image. You can start many containers from one image.",
        ),
        (
            "What does a Dockerfile do?",
            "A Dockerfile is a text file of instructions for building an image: the base image (FROM), copying files, installing dependencies (RUN) and the command that starts the app (CMD). It makes the environment reproducible.",
        ),
        (
            "How do you keep data when a container is removed?",
            "A container's own storage disappears when the container is removed. Use volumes (or bind mounts) to keep data outside the container, for example -v mydata:/var/lib/mysql, so it survives restarts and removal.",
        ),
    ],
    "Linux": [
        (
            "How do file permissions work, and what does chmod do?",
            "Each file has read, write and execute permissions for the owner, the group and others. chmod changes them, either with letters (chmod u+x script.sh) or with numbers (chmod 755 file, where 7 means rwx and 5 means r-x).",
        ),
        (
            "How do you find which process is using a port or a lot of memory?",
            "Use ps aux or top (or htop) to see which processes use the most CPU or memory, and ss -tulpn or lsof -i :8000 to find the process using a port. Then you can stop it with kill.",
        ),
        (
            "What does grep do? Give an example.",
            "grep searches text for lines that match a pattern. For example, grep -rn 'error' /var/log finds the word 'error' in all files under that folder and shows line numbers, and -i ignores upper and lower case.",
        ),
    ],
    "AWS": [
        (
            "What is the difference between EC2 and Lambda?",
            "EC2 gives you virtual servers that you manage and that run continuously, and you pay while they run. Lambda runs your code only when it is triggered, with no servers to manage, and you pay per execution, which suits short, event-driven tasks.",
        ),
        (
            "What is S3 used for?",
            "S3 is object storage for any amount of files, such as images, backups, logs and static websites, reached through URLs and APIs. It is durable, scalable and charged by the storage used and the requests made.",
        ),
        (
            "What is an IAM role?",
            "An IAM role is a set of permissions that an AWS service or user can temporarily assume, without long-term passwords or keys. For example, an EC2 instance can use a role that allows reading one S3 bucket. Follow the principle of least privilege.",
        ),
    ],
    "Azure": [
        (
            "What is an Azure resource group?",
            "A resource group is a container that holds related Azure resources, such as a web app, its database and its storage, so you can manage, monitor, control access to and delete them together.",
        ),
        (
            "What is the difference between Azure virtual machines and App Service?",
            "A virtual machine gives you full control of the operating system, but you manage updates and scaling. App Service is a managed platform for web apps and APIs: you deploy your code and Azure handles the servers, patching and scaling.",
        ),
        (
            "What is Azure Active Directory (now Microsoft Entra ID) used for?",
            "Microsoft Entra ID (formerly Azure Active Directory) is Azure's identity service. It handles sign-in, single sign-on, multi-factor authentication and access control for users and apps.",
        ),
    ],
    "Excel": [
        (
            "What is the difference between VLOOKUP and INDEX-MATCH?",
            "VLOOKUP searches the first column of a range and returns a value from a column to the right, given by its position number. INDEX-MATCH can look in any direction, does not break when columns are inserted and is more flexible. XLOOKUP is the modern replacement for both.",
        ),
        (
            "How do you build a pivot table, and when is it useful?",
            "A pivot table summarises a large table by dragging fields into rows, columns, values and filters, for example total sales by region and month. It gives quick analysis without writing formulas. Refresh it when the data changes.",
        ),
        (
            "How do you clean messy data in Excel?",
            "Remove duplicates, fix spacing with TRIM, correct text case, split columns with Text to Columns, convert text to real numbers and dates, deal with blanks, use Find and Replace, and use data validation to prevent new errors. Keep a copy of the raw data.",
        ),
    ],
    "Power BI": [
        (
            "What is the difference between a measure and a calculated column?",
            "A calculated column is computed row by row when the data loads and is stored in the table. A measure is calculated when the report runs, using the current filters, such as total sales. Use measures for aggregations and columns for row-level values.",
        ),
        (
            "What is DAX?",
            "DAX (Data Analysis Expressions) is the formula language of Power BI. You use it to create measures, calculated columns and tables, for example Total Sales = SUM(Sales[Amount]).",
        ),
        (
            "How do you design a dashboard for a non-technical audience?",
            "Start with the audience's key questions, show the most important numbers first, use simple charts, consistent colours, clear titles and filters, avoid clutter, and test the dashboard with a real user.",
        ),
    ],
    "Tableau": [
        (
            "What is the difference between a dimension and a measure?",
            "Dimensions are categories used to slice data, such as region, product or date. Measures are numeric values that you aggregate, such as sales or profit. Dimensions usually create the groups, and measures decide their size.",
        ),
        (
            "What is a calculated field?",
            "A calculated field is a new field that you define with a formula using existing fields, such as Profit Ratio = SUM([Profit]) / SUM([Sales]). It lets you create metrics and groupings that are not in the raw data.",
        ),
        (
            "How do you choose the right chart for your data?",
            "Match the chart to the question: lines for trends over time, bars for comparing categories, scatter plots for relationships and maps for geography. Avoid pie charts with many slices, and keep the design simple.",
        ),
    ],
    "Jira": [
        (
            "How do you use Jira to track a sprint?",
            "Create a sprint with a goal, move prioritised issues from the backlog into it, assign them, track progress on the sprint board and the burndown chart, update issue status daily, and finish with a sprint review and a retrospective.",
        ),
        (
            "What is the difference between an epic, a story and a task?",
            "An epic is a large body of work that is split into stories. A story is a feature written from the user's point of view. A task is a smaller piece of technical work, and sub-tasks break it down further.",
        ),
        (
            "How do you write a good ticket?",
            "Give it a clear title, a description of the problem or goal, acceptance criteria that say when it is done, steps to reproduce for bugs, expected and actual behaviour, screenshots or logs, and a priority and an estimate.",
        ),
    ],
    "VS Code": [
        (
            "How do you set up a debugger and breakpoints in VS Code?",
            "Open the Run and Debug panel, create a launch configuration (VS Code can generate one for your language), set breakpoints by clicking beside a line number, press F5, then step through the code and inspect variables, the call stack and the watch window.",
        ),
        (
            "How do you keep code style consistent with formatters and linters?",
            "Install a formatter (Prettier or Black) and a linter (ESLint, Pylint or Flake8), turn on format on save, and share the settings and config files in the repository so the whole team gets the same style.",
        ),
        (
            "What is the difference between user settings and workspace settings?",
            "User settings apply to every project on your computer. Workspace settings are stored in the project's .vscode folder, override the user settings for that project and can be shared with the team through version control.",
        ),
    ],
    "Selenium": [
        (
            "What locators does Selenium offer, and which do you prefer?",
            "ID, name, class name, tag name, link text, CSS selectors and XPath. Prefer a stable ID or a clear CSS selector, use XPath when you need to navigate the page structure, and avoid fragile, very long paths.",
        ),
        (
            "How do you handle dynamic elements and waits?",
            "Use explicit waits (WebDriverWait with expected conditions) to wait until an element is present, visible or clickable, instead of fixed sleeps. Implicit waits set one global timeout, and mixing both kinds can cause confusing delays.",
        ),
        (
            "What is the Page Object Model?",
            "The Page Object Model creates a class for each page that holds its locators and actions, such as login(user, password). Tests call these methods instead of raw locators, which reduces duplication and makes tests easier to maintain.",
        ),
    ],
    "Kubernetes": [
        (
            "What is a pod?",
            "A pod is the smallest deployable unit in Kubernetes: one or more containers that share networking and storage and run together on the same node. Pods are temporary, so you normally manage them through a Deployment.",
        ),
        (
            "What is the difference between a Deployment and a Service?",
            "A Deployment describes the desired state of your app, such as how many replicas to run and which image, and handles rolling updates. A Service gives a set of pods a stable network address and load-balances traffic to them, even as pods are replaced.",
        ),
        (
            "What does Kubernetes do when a container crashes?",
            "The kubelet restarts the container according to the pod's restart policy, and a Deployment (through its ReplicaSet) replaces failed pods to keep the desired number running. Liveness and readiness probes help Kubernetes detect unhealthy containers.",
        ),
    ],
    "Machine Learning": [
        (
            "Explain overfitting and how to prevent it.",
            "Overfitting means the model learns the training data, including its noise, and performs poorly on new data. You can spot it when training accuracy is high and validation accuracy is low. Prevent it with more data, simpler models, regularisation, cross-validation and early stopping.",
        ),
        (
            "What is the difference between supervised and unsupervised learning?",
            "Supervised learning learns from labelled examples to predict a known target, such as classifying spam or predicting prices. Unsupervised learning finds structure in unlabelled data, such as grouping customers with clustering.",
        ),
        (
            "How do you choose an evaluation metric?",
            "Choose it from the problem and the cost of mistakes. For balanced classification, accuracy can be enough, but for imbalanced data use precision, recall, F1 or ROC-AUC. For regression use MAE or RMSE.",
        ),
    ],
    "Deep Learning": [
        (
            "What is backpropagation?",
            "Backpropagation computes how much each weight contributed to the error by applying the chain rule from the output layer back to the input. An optimizer such as gradient descent then uses the gradients to update the weights.",
        ),
        (
            "What are activation functions, and why do we need them?",
            "They add non-linearity, so a network can learn complex patterns. Without them, many layers would collapse into a single linear function. Common ones are ReLU, sigmoid, tanh and softmax.",
        ),
        (
            "When would you use a CNN, and when an RNN or a transformer?",
            "CNNs suit images and grid-like data, because they detect local patterns. RNNs process sequences step by step but have been largely replaced by transformers, which use attention to handle long sequences in parallel and power modern language models.",
        ),
    ],
    "NLP": [
        (
            "What is the difference between stemming and lemmatization?",
            "Stemming chops word endings by rules and may produce non-words, such as 'studies' becoming 'studi'. Lemmatization uses vocabulary and grammar to return the real base word, such as 'studies' becoming 'study'. Lemmatization is more accurate but slower.",
        ),
        (
            "What is TF-IDF?",
            "TF-IDF scores how important a word is to a document: term frequency (how often it appears in the document) multiplied by inverse document frequency (how rare it is across all documents). Common words get low scores and distinctive words get high scores.",
        ),
        (
            "What are word embeddings?",
            "Word embeddings represent words as dense vectors of numbers so that words with similar meanings are close together, as in Word2Vec and GloVe. Modern models create contextual embeddings, where the vector depends on the sentence.",
        ),
    ],
    "Data Analysis": [
        (
            "How do you approach a dataset you have never seen before?",
            "Understand the goal first, then look at the structure, the columns and data types, summary statistics and missing values, check for duplicates and outliers, plot distributions and relationships, clean the data, and write down your assumptions before drawing conclusions.",
        ),
        (
            "How do you handle outliers and missing values?",
            "First check whether they are errors or real values. Fix or remove errors, and keep real outliers but consider robust measures such as the median. For missing values, drop them, fill them with the mean, the median or a model, or flag them, depending on how much is missing and why.",
        ),
        (
            "Tell me about an insight you found in data and how you shared it.",
            "Use the STAR structure: the situation and the question, the data you used and the analysis you did, the insight you found with numbers, and the action it led to. Mention how you presented it, such as a clear chart for the audience.",
        ),
    ],
    "Data Science": [
        (
            "Describe the steps of a data science project, from the question to deployment.",
            "Define the problem, collect and clean the data, explore it, build features, train and evaluate models, choose the best one, deploy it, then monitor and improve it. Communication with stakeholders happens at every step.",
        ),
        (
            "How do you explain a model's results to non-technical people?",
            "Start with the business question and the answer in plain words, use simple visuals and examples, avoid jargon, explain what the model can and cannot do and how confident it is, and focus on the decision it supports.",
        ),
        (
            "What is the bias-variance tradeoff?",
            "Bias is the error from a model that is too simple and misses patterns (underfitting). Variance is the error from a model that is too sensitive to the training data (overfitting). Reducing one often increases the other, so you look for a balance.",
        ),
    ],
    "REST API": [
        (
            "What are the main HTTP methods, and what does each do?",
            "GET reads data, POST creates data, PUT replaces a resource, PATCH changes part of it and DELETE removes it. GET should never change data, and PUT and DELETE are idempotent, meaning repeating them has the same effect as doing them once.",
        ),
        (
            "What makes an API RESTful?",
            "A RESTful API uses URLs to identify resources (such as /users/5), standard HTTP methods for actions, stateless requests where each one carries everything the server needs, and standard status codes and formats such as JSON.",
        ),
        (
            "How would you handle authentication and errors in an API?",
            "Authenticate with tokens such as JWT or with API keys, always over HTTPS, and authorise each resource. Return the right status codes (400, 401, 403, 404, 500) with a clear JSON error message, and never expose internal details.",
        ),
    ],
    "OOP": [
        (
            "Explain the four pillars of object-oriented programming.",
            "Encapsulation (hiding data behind methods), abstraction (showing only what is necessary), inheritance (reusing and extending a parent class) and polymorphism (using different objects through the same interface).",
        ),
        (
            "What is the difference between inheritance and composition?",
            "Inheritance models an 'is-a' relationship, such as a Dog is an Animal, while composition models 'has-a', such as a Car has an Engine. Prefer composition, because it is more flexible and avoids tight coupling and deep hierarchies.",
        ),
        (
            "What is polymorphism? Give an example.",
            "Polymorphism means one interface with many forms. For example, a draw() method works on Circle and Square objects and each draws itself differently, and the calling code does not need to know which type it has.",
        ),
    ],
    "Agile": [
        (
            "What happens in a sprint, from planning to retrospective?",
            "In sprint planning the team picks work for a short cycle, usually one to four weeks. Daily stand-ups track progress and blockers. At the end there is a review to demonstrate the work and a retrospective to improve the way of working.",
        ),
        (
            "What is the difference between Scrum and Kanban?",
            "Scrum works in fixed-length sprints with defined roles and ceremonies. Kanban is a continuous flow on a board, with limits on work in progress and no fixed iterations. Scrum suits planned increments, and Kanban suits steady, changing work such as support.",
        ),
        (
            "How do you handle requirements that change midway?",
            "Agile welcomes change. Keep the backlog prioritised, deliver in small increments, get regular feedback from stakeholders, discuss the impact of changes openly, and adjust the plan at the next sprint planning.",
        ),
    ],
    "Testing": [
        (
            "What is the difference between unit, integration and end-to-end tests?",
            "Unit tests check a small piece of code in isolation, such as one function. Integration tests check that parts work together, such as code and a database. End-to-end tests check a whole user journey through the real interface. Aim for many unit tests, fewer integration tests and few end-to-end tests.",
        ),
        (
            "What makes a test good?",
            "It is fast, independent of other tests, repeatable, tests one behaviour, has a clear name, fails for a clear reason, and checks results rather than implementation details.",
        ),
        (
            "How do you decide what to test?",
            "Test the important behaviour and the risky logic first: the main user flows, calculations, edge cases, error handling and bugs you have already fixed. Do not spend time testing trivial code or third-party libraries.",
        ),
    ],
    "Communication": [
        (
            "Tell me about a time you explained something technical to a non-technical person.",
            "Use the STAR method: describe the situation and the person, how you avoided jargon, used an analogy or a diagram, and checked their understanding, and the result, for example that they could make a decision.",
        ),
        (
            "How do you handle a disagreement with a teammate?",
            "Listen first and try to understand their point of view, discuss facts and goals rather than personalities, look for a compromise or test both ideas, and involve a lead only if you cannot agree. Give a real example.",
        ),
        (
            "How do you check that your message was understood?",
            "Ask the other person to summarise in their own words or to ask questions, watch their reactions, use examples, follow up in writing and invite feedback.",
        ),
    ],
    "Teamwork": [
        (
            "Tell me about a time you worked in a team and something went wrong.",
            "Use STAR: describe the project and the problem, say how you stayed calm, communicated and helped fix it, focus on solutions instead of blame, and end with what the team learned or changed.",
        ),
        (
            "What do you do when a teammate is not contributing?",
            "First speak to the teammate privately and ask whether something is blocking them, offer help, clarify roles and deadlines, and only if it continues raise it with the team lead, focusing on the work rather than the person.",
        ),
        (
            "What role do you usually take in a team?",
            "Be honest about the role you naturally take, such as coordinator, implementer or reviewer, give an example, and show that you can adapt to what the team needs.",
        ),
    ],
    "Leadership": [
        (
            "Tell me about a time you led a project or a group.",
            "Pick a real example, such as a college project: explain the goal, how you divided the tasks, kept people informed and handled problems, and the result. Credit your teammates.",
        ),
        (
            "How do you motivate people who are struggling?",
            "Find out what is causing the struggle, offer support or training, break the work into smaller goals, recognise progress, and make sure they know their work matters.",
        ),
        (
            "How do you give difficult feedback?",
            "Be specific and timely, talk in private, describe the behaviour and its impact rather than judging the person, listen to their side, and agree on the next steps.",
        ),
    ],
    "Problem Solving": [
        (
            "Tell me about the hardest bug or problem you have solved.",
            "Use STAR: describe the problem, how you reproduced it, the steps you took, such as reading logs, isolating the cause and testing ideas, the fix, and what you learned or added to stop it coming back.",
        ),
        (
            "How do you approach a problem you have never seen before?",
            "Clarify the problem and the goal, break it into smaller parts, look for similar problems you have solved, try the simplest solution first, test as you go, check the documentation, and ask for feedback.",
        ),
        (
            "How do you decide when to ask for help?",
            "Try on your own for a reasonable, set time, such as 30 to 60 minutes, and prepare what you tried and what you expect. Ask when you are blocked or a deadline is at risk, with a clear question.",
        ),
    ],
}

# Questions for the newer skills
QUESTIONS.update({'Flutter': [('What is a widget in Flutter?',
              'A widget is a building block of the interface, such as text, a button or a layout. '
              'Widgets are nested to form a tree that describes the screen.'),
             ('What is the difference between StatelessWidget and StatefulWidget?',
              'A StatelessWidget does not hold changing data. A StatefulWidget keeps state in a '
              'separate object and rebuilds the screen when setState is called.'),
             ('What is hot reload?',
              'Hot reload puts changed code into the running app in seconds while usually keeping '
              'its current state, which makes building screens much faster.')],
 'Dart': [('What is null safety in Dart?',
           'Variables cannot be null unless their type ends with a question mark. This lets the '
           'compiler catch many null errors before the app runs.'),
          ('What is the difference between final and const?',
           'A final variable is assigned once, possibly while the program runs. A const value must '
           'already be known when the program is compiled.'),
          ('How does Dart handle asynchronous work?',
           'It uses Future for a value that arrives later and Stream for a series of values, with '
           'async and await to write the code in a readable way.')],
 'Firebase': [('What is Firebase?',
               'Firebase is a Google platform that gives apps ready services such as '
               'authentication, databases, file storage, hosting and notifications.'),
              ('What is Cloud Firestore?',
               'Firestore is a NoSQL database that stores documents inside collections and can '
               'send live updates to the apps that are listening for changes.'),
              ('Why are Firebase security rules important?',
               'They decide who can read or write data. Without strict rules, anyone who reaches '
               'the project could view or change information belonging to others.')],
 'Figma': [('What is a component in Figma?',
            'A component is a reusable design element, such as a button. Changing the main '
            'component updates its instances, which keeps screens consistent.'),
           ('What is Auto Layout?',
            'Auto Layout arranges items in a frame with set spacing and padding, so the design '
            'adjusts when text or content changes size.'),
           ('What is prototyping?',
            'Prototyping links screens with clicks and transitions so that people can try the flow '
            'and give feedback before any code is written.')],
 'Express.js': [('What is Express.js?',
                 'Express is a small web framework for Node.js used to define routes, handle '
                 'requests and send responses when building websites and APIs.'),
                ('What is middleware?',
                 'Middleware is a function that runs between the request and the response. It can '
                 'log, check login, read the body or pass control to the next step.'),
                ('How do you handle errors in Express?',
                 'Define an error middleware with four arguments after the routes, pass errors to '
                 'it with next, and return a safe message with a suitable status code.')],
 'Jenkins': [('What is Jenkins?',
              'Jenkins is an open-source automation server used to build, test and deploy software '
              'automatically whenever the code changes.'),
             ('What is a Jenkins pipeline?',
              'A pipeline describes the stages such as build, test and deploy as code, usually in '
              'a Jenkinsfile kept in the same repository as the project.'),
             ('What is continuous integration?',
              'Developers merge their work often, and every change is built and tested '
              'automatically so that problems are found early and are easier to fix.')],
 'Networking': [('What is the difference between TCP and UDP?',
                 'TCP makes a connection and delivers data reliably and in order. UDP sends '
                 'without these guarantees, which is faster and suits live audio or games.'),
                ('What is DNS?',
                 'The Domain Name System translates a name such as a website address into the IP '
                 'address that computers use to find the server.'),
                ('What is an IP address?',
                 'It is a number that identifies a device on a network so data can be sent to it. '
                 'IPv4 uses 32 bits and IPv6 uses 128 bits.')],
 'Cybersecurity': [('What is SQL injection and how do you prevent it?',
                    'Attacker input changes the meaning of a database query. Prevent it with '
                    'parameterized queries, input validation and limited database permissions.'),
                   ('What is the difference between hashing and encryption?',
                    'Hashing is one-way and is used to check passwords. Encryption can be reversed '
                    'with the right key and is used to keep data secret.'),
                   ('What is phishing?',
                    'Phishing is a fake message or website that tricks people into giving '
                    'passwords or running harmful files. Training and two-factor login reduce the '
                    'risk.')]})
