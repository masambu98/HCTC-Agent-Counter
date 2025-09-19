# Contributing to HCTC Agent Counter

Thank you for considering contributing to HCTC Agent Counter! We welcome all contributions that help improve the application.

## How to Contribute

### Reporting Bugs
1. Check if the bug has already been reported in the [Issues](https://github.com/yourusername/HCTC-Agent-Counter/issues) section
2. If not, create a new issue with a clear title and description
3. Include steps to reproduce the bug and any error messages

### Suggesting Enhancements
1. Open an issue with the "enhancement" label
2. Describe the feature and why it would be useful
3. Include any relevant screenshots or mockups

### Making Code Changes
1. Fork the repository
2. Create a new branch for your feature/bugfix: `git checkout -b feature/your-feature-name`
3. Make your changes and commit them with a clear message
4. Push to your fork and create a Pull Request

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/HCTC-Agent-Counter.git
   cd HCTC-Agent-Counter
   ```

2. Set up a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r dev_requirements.txt
   ```

4. Run tests:
   ```bash
   pytest
   ```

## Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) for Python code
- Use type hints for better code documentation
- Write docstrings for all public functions and classes
- Keep lines under 100 characters
- Use meaningful variable and function names

## Pull Request Process

1. Ensure all tests pass
2. Update the README.md with details of changes if needed
3. Include relevant tests for new features or bug fixes
4. The PR will be reviewed by the maintainers
5. Once approved, it will be merged into the main branch

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
