
import os
import sys
import argparse


def read_list_file(file_path):
    """
    Read a list file (.il or .wl) and return the list of patterns.
    """
    try:
        with open(file_path, 'r') as file:
            return [line.strip() for line in file if line.strip()]
    except FileNotFoundError:
        print(f"List file not found: {file_path}")
        return []


def match_pattern(path, patterns):
    """
    Check if a given path matches any of the patterns in the list.
    """
    for pattern in patterns or []:
        if pattern in path:
            return True
    return False


def save_project_structure_and_files(
    root_path,
    output_file,
    ignore_list=None,
    whitelist=None,
    absolute_paths=False
):
    """
    Save the project structure and contents of all files in the project
    to a text file, considering ignore and whitelist.

    By default, file paths are relative to the project root.
    If absolute_paths=True, absolute file paths are used.
    """
    project_structure = []
    file_contents = []

    # Get absolute path to project root
    root_path = os.path.abspath(root_path)

    for root, dirs, files in os.walk(root_path):
        # Filter directories and files based on ignore_list and whitelist
        dirs[:] = [
            d for d in dirs
            if not match_pattern(d, ignore_list) and
               (not whitelist or match_pattern(d, whitelist))
        ]

        files = [
            f for f in files
            if not match_pattern(f, ignore_list) and
               (not whitelist or match_pattern(f, whitelist))
        ]

        for file in files:
            full_path = os.path.abspath(os.path.join(root, file))

            if absolute_paths:
                file_path = full_path
            else:
                file_path = os.path.relpath(full_path, root_path)

            # Normalize path separators
            normalized_path = file_path.replace("\\", "/")

            project_structure.append(normalized_path)

            try:
                with open(full_path, 'r') as f:
                    content = f.read()

                file_contents.append(
                    f"{normalized_path}:\n```\n{content}\n```\n"
                )

            except Exception as e:
                file_contents.append(
                    f"{normalized_path}:\n```\nError reading file: {e}\n```\n"
                )

    with open(output_file, 'w') as f:
        f.write("Project Structure:\n")
        f.write("\n".join(project_structure) + "\n\n")
        f.write("File Contents:\n")
        f.write("\n".join(file_contents))


def main():
    script_dir = os.path.dirname(__file__)
    il_file = os.path.join(script_dir, '.il')
    wl_file = os.path.join(script_dir, '.wl')

    parser = argparse.ArgumentParser(
        description="Save project structure and file contents."
    )

    parser.add_argument(
        "--il",
        help="Use ignore list (.il file)",
        action="store_true"
    )

    parser.add_argument(
        "--wl",
        help="Use whitelist (.wl file)",
        action="store_true"
    )

    parser.add_argument(
        "--show-locations",
        help="Show the location of the .il and .wl files",
        action="store_true"
    )

    parser.add_argument(
        "--absolute-paths",
        help="Use absolute file paths instead of relative paths",
        action="store_true"
    )

    args = parser.parse_args()

    if args.show_locations:
        print("IL file is located at:", il_file)
        print("WL file is located at:", wl_file)
        sys.exit(0)

    ignore_list = read_list_file(il_file) if args.il else None
    whitelist = read_list_file(wl_file) if args.wl else None

    save_project_structure_and_files(
        '.',
        'project_contents.txt',
        ignore_list,
        whitelist,
        absolute_paths=args.absolute_paths
    )


if __name__ == "__main__":
    main()
