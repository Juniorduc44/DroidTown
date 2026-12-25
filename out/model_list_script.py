import os

files = []
for root, dirs, files_in_dir in os.walk('agents/'):
    for file in files_in_dir:
        if file.endswith('.py'):
            files.append(os.path.join(root, file))

for f in files:
    print(f)

print(f"Total: {len(files)} files.")
