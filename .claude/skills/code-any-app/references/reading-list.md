# Reading list: free books, official docs and GitHub collections

Use these to learn a language or framework properly, rather than guessing from
fragments. Start with the official tour, build a small slice, then read deeper
where the work needs it.

Most of the books below come from the EbookFoundation free-programming-books list
(CC BY 4.0), which has many more for each language:
https://github.com/EbookFoundation/free-programming-books

## Official tours and docs (read these first)

| Topic | Start here |
|---|---|
| Web platform (HTML, CSS, JavaScript) | MDN, Learn web development: https://developer.mozilla.org/en-US/docs/Learn_web_development, and web.dev Learn: https://web.dev/learn |
| TypeScript | The TypeScript Handbook: https://www.typescriptlang.org/docs/handbook/ |
| React | https://react.dev/learn |
| Next.js | https://nextjs.org/docs |
| Python | The official tutorial: https://docs.python.org/3/tutorial/, and the uv docs: https://docs.astral.sh/uv/ |
| Go | A Tour of Go: https://go.dev/tour/, and Effective Go: https://go.dev/doc/effective_go |
| Rust | The Rust Programming Language: https://doc.rust-lang.org/book/ |
| Swift / SwiftUI | The Swift Programming Language: https://docs.swift.org/swift-book/, and the SwiftUI tutorials: https://developer.apple.com/tutorials/swiftui |
| Kotlin / Android | Kotlin docs: https://kotlinlang.org/docs/home.html, and Android Basics with Compose: https://developer.android.com/courses/android-basics-compose/course |
| Dart / Flutter | The Dart language tour: https://dart.dev/language, the Flutter docs: https://docs.flutter.dev/, and the Flutter cookbook: https://docs.flutter.dev/cookbook |
| Expo / React Native | https://docs.expo.dev/ and https://reactnative.dev/docs/getting-started |
| Java | https://dev.java/learn/ |
| C# / .NET | https://learn.microsoft.com/dotnet/csharp/ |
| SQL / PostgreSQL | The PostgreSQL tutorial: https://www.postgresql.org/docs/current/tutorial.html |
| Security | OWASP Cheat Sheet Series: https://cheatsheetseries.owasp.org/ |
| Accessibility | WCAG 2.2 quick reference: https://www.w3.org/WAI/WCAG22/quickref/ |

## Free books by language

**JavaScript and TypeScript**
- Eloquent JavaScript, 4th edition: https://eloquentjavascript.net
- The Modern JavaScript Tutorial: https://javascript.info
- You Don't Know JS: https://github.com/getify/You-Dont-Know-JS
- TypeScript Deep Dive: https://basarat.gitbooks.io/typescript/

**Python**
- Think Python, 3rd edition: https://greenteapress.com/wp/think-python-3rd-edition/
- Automate the Boring Stuff with Python, 3rd edition: https://automatetheboringstuff.com/3e/
- Python for Data Analysis: https://wesmckinney.com/book/
- Full Stack Python, on web apps and deployment: https://www.fullstackpython.com

**Go**
- Go by Example: https://gobyexample.com
- Learn Go with Tests: https://quii.gitbook.io/learn-go-with-tests/

**Rust**
- Rust by Example: https://doc.rust-lang.org/stable/rust-by-example
- Rustlings, small exercises: https://github.com/rust-lang/rustlings

**Kotlin, Java and C#**
- Kotlin Notes for Professionals: https://goalkicker.com/KotlinBook/
- The same site has notes for Java and C#: https://goalkicker.com

**SQL and databases**
- Use The Index, Luke!, on SQL performance and indexing: https://use-the-index-luke.com

**Tools and craft**
- The Linux Command Line: https://linuxcommand.org/tlcl.php
- Pro Git: https://git-scm.com/book
- The Missing Semester of Your CS Education, on shell, editors, git and debugging:
  https://missing.csail.mit.edu/
- Software Engineering at Google, on testing, code review and large codebases:
  https://abseil.io/resources/swe-book
- The Architecture of Open Source Applications, on how real systems are built:
  https://aosabook.org

## GitHub collections worth fetching

Fetch these with the sparse-clone method in `reuse-and-licences.md`. Check each
one's licence before copying anything.

| Repository | What it has | Licence | Use |
|---|---|---|---|
| EbookFoundation/free-programming-books | Free books and courses for every language | CC BY 4.0 | Find more learning material |
| github/awesome-copilot | Instruction files for languages and frameworks, such as Go, Rust, Swift, Next.js, Python, Java and Flutter | MIT | Read the file for your stack before coding. Adapting it is fine, with credit. |
| obra/superpowers | Process skills: test-driven development, systematic debugging, verification before completion, writing plans | MIT | The working habits this skill's sections 5 and 6 follow |
| expo/skills | Expo's own skills: Router, native UI, EAS Build, Update and Submit, SDK upgrades | MIT | Install them with `skill-autopilot` for serious Expo work |
| trailofbits/skills | Security reviews, modern Python tooling, supply-chain auditing | CC BY-SA 4.0 | Read and paraphrase. Don't copy text into differently licensed work. |
| JetBrains/junie-guidelines | Coding guidelines for many stacks | No licence file | Read only |

## How to learn a new stack fast

1. **Tour.** Spend an hour on the official tour or tutorial. Write down the
   idioms and the tools.
2. **Smallest slice.** Build one screen or endpoint, end to end, with one test,
   and deploy it if it will be deployed.
3. **Compare.** Read one well-kept open-source app in the same stack. Look at
   how it structures folders, handles errors and tests.
4. **Card.** Add or update the language's card in `languages.md` with what you
   learned: the toolchain, checks, idioms and pitfalls.
