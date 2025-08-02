import os

def print_tree(start_path='.', prefix=''):
    items = sorted(os.listdir(start_path))
    for index, item in enumerate(items):
        path = os.path.join(start_path, item)
        connector = '└── ' if index == len(items) - 1 else '├── '
        print(prefix + connector + item)
        if os.path.isdir(path):
            extension = '    ' if index == len(items) - 1 else '│   '
            print_tree(path, prefix + extension)

if __name__ == "__main__":
    root_dir = os.path.abspath(".")  # או שנה לשם תיקיה שתרצה
    print(f"\n📂 Tree for: {root_dir}\n")
    print_tree(root_dir)
