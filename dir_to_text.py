import os

def list_directories(start_path, max_depth=5):
    start_level = start_path.count(os.path.sep)
    for root, dirs, _ in os.walk(start_path):
        current_level = root.count(os.path.sep) - start_level
        if current_level < max_depth:
            for directory in dirs:
                yield os.path.relpath(os.path.join(root, directory), start_path)
        else:
            # Remove directories from the list to prevent os.walk from traversing them
            dirs[:] = []

def main():
    start_path = input("Enter the path of your codebase directory: ")
    output_file = input("Enter the name of the output text file (e.g. output.txt): ")

    with open(output_file, 'w') as f:
        for directory_path in list_directories(start_path):
            f.write(directory_path + '\n')

    print(f"Directory paths have been exported to {output_file}.")

if __name__ == '__main__':
    main()
