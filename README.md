# BookMyShow — Movie Ticket Booking System (LLD)

Low-Level Design (LLD) implementation of **BookMyShow** in both **Java** (`bookmyshow_java/`) and **Python** (`bookmyshow_python/`), based on **Code-N-Code's LLD Masterclass**.

## References

- **GitHub Source**: [Code-N-Code/codencode-lld-masterclass — `JAVA/bookmyshow`](https://github.com/Code-N-Code/codencode-lld-masterclass/tree/main/JAVA/bookmyshow)
- **YouTube Lecture**: [L17: Movie Booking System | Low Level Design — Code-N-Code](https://youtu.be/1nLhwk0rDYo?si=R9Qez8RLvuw9hOrz)

## Project Structure

```text
.
├── bookmyshow_java/        # Java implementation (package bookmyshow)
└── bookmyshow_python/      # Python 3.12 port + unit/concurrency tests
```

## Run Python (`bookmyshow_python/`)

Run the demo:
```bash
python3 -m bookmyshow_python.Main
```

Run the test suite:
```bash
python3 -m unittest discover -s bookmyshow_python/tests -v
```

## Run Java (`bookmyshow_java/`)

```bash
mkdir -p out
javac -d out $(find bookmyshow_java -name "*.java")
java -cp out bookmyshow.Main
```
