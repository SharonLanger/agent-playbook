# Adapters

`fake.py` prepares invocation-local options and delivers the configured sequence
of simulated file-tool calls through `fake_mapper.py`. The mapper's message
format is private to the fake. Paths are virtual fixture data. Each scripted
target represents a file, with its parent path components representing folders.
Permission checks compare these lexical paths without opening project files.

SDK-specific implementations belong in separate provider folders when introduced.

Follow [the guarded project structure](../../../../../designs/project-structure.md).
