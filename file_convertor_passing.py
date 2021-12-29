# required libraries
import json
import pathlib
import os
import toml
import sys


# creates directories to save the converted files
def make_directory():
    os.mkdir(os.path.join(os.path.dirname(__file__), "file_convertor_results"))


# Files paths of all converted files
outputs = []


class PythonFileConverter:

    def __init__(self, filename: str, func_name: str = None, docstrings: bool = False):
        """
        Arguments of the PythonFileConvertor class:
        :param str filename:
             source file with ".py" extension, which will be convert to Markdown and Jupyter notebook.
        :param str func_name:
             function name in source file which is to be removed and keep the content of the function as it is.
             function name method is converted to plain format.
        :param bool docstrings: optional
             if True, doc_strings of the func_name method will be removed and vice-verse.
        """
        check_ist = ['py']
        self.filename = filename
        self.func_name = func_name
        self.docstrings = docstrings

        # checks the file extension and if not supported raises the exception error
        if self.filename.split('.')[1] not in check_ist:
            raise Exception(' ".py" or ".ipynb" or ".md"  file extensions are supported')
        # structure or process of the file convertor
        if os.path.exists('file_convertor_results'):
            pass
        else:
            make_directory()

    def run(self):
        if "/" in self.filename:
            if os.path.exists(os.path.join(os.path.dirname(__file__) + "/file_convertor_results/",
                                           self.filename.split('/')[-1].split('.')[0])):
                pass
            else:
                os.mkdir(os.path.join(os.path.dirname(__file__) + "/file_convertor_results/",
                                      self.filename.split('/')[-1].split('.')[0]))
            if self.filename.split('/')[-1].split('.')[1] == 'py':
                self.convert_to_python_plain_format()

                return self.py_2_md_and_nb()
        else:
            if os.path.exists(os.path.join(os.path.dirname(__file__) + "/file_convertor_results/",
                                           self.filename.split('.')[0])):
                pass
            else:
                os.mkdir(os.path.join(os.path.dirname(__file__) + "/file_convertor_results/",
                                      self.filename.split('.')[0]))
            if self.filename.split('.')[1] == 'py':
                self.convert_to_python_plain_format()

                return self.py_2_md_and_nb()

    # This method coverts the "if __name__=='__main'" contain python file to normal format which is executable in \
    # jupyter notebook.
    def convert_to_python_plain_format(self):
        if "/" in self.filename:
            example_file = self.filename
            example_file = os.path.abspath(example_file)
            with open(example_file, "r") as file:
                content = file.read()

            # Split for main options
            main_names = [
                "if __name__ == '__main__':",
                "if __name=='main__':",
                'if __name__ == "__main__":',
                'if __name=="main__":',
            ]

            # checking different types of main_names in source file
            for main_name in main_names:
                if main_name in content and self.func_name is not None:
                    for _main_name in main_names:
                        if _main_name in content:
                            content = _main_name.join(content.split(_main_name)[:-1])
                            break  # Only allow one option

                    func_name = "def " + self.func_name
                    parts = content.split(func_name)

                    # more than once the given function is present in source file raises value error.
                    if len(parts) > 2:
                        raise ValueError(f"'{func_name}' occurs more than once in file. Cant convert!")

                    # if passing is used in the source file itself then it removes passing \
                    # import statement in the source file.
                    if 'from file_convertor_passing import passing' in parts[0]:
                        parts[0] = parts[0].replace('from file_convertor_passing import passing', "")
                    content_out, part_to_convert = parts

                    arguments = part_to_convert[:part_to_convert.find("):")]
                    arguments = arguments.replace("(", "").replace("\n", "").replace("\s", "").split(",")
                    arguments = [arg.replace("=", " = ").strip() for arg in arguments]
                    rest = part_to_convert[part_to_convert.find("):") + 2:]

                    # If docstrings argument is True, it removes the docstrings of the given function.
                    if '"""' in rest and self.docstrings == True:
                        rest_lines = rest.split('"""')
                        rest_lines[1] = rest_lines[1].replace(rest_lines[1], "\n")
                        rest_lines = rest_lines[2].split('\n')

                    else:
                        rest_lines = rest.split('\n')

                    for line in arguments:
                        content_out += line + "\n"
                    for line in rest_lines:
                        # checking for return statement
                        if "return" in line[4:]:
                            content_out += line[4:].replace("return ", "") + '\n'
                        else:
                            content_out += line[4:] + '\n'

                    plain_file = os.path.dirname(__file__) + "/file_convertor_results" + \
                                 '/' + self.filename.split('/')[-1].split('.')[0] + '/' + \
                                 self.filename.split('/')[-1].split('.')[0] \
                                 + '_plain.py'
                    with open(plain_file, "w+") as file:
                        file.write(content_out)
                else:
                    pass
        else:
            example_file = self.filename
            example_file = os.path.abspath(example_file)
            with open(example_file, "r") as file:
                content = file.read()

            # Split for main options
            main_names = [
                "if __name__ == '__main__':",
                "if __name=='main__':",
                'if __name__ == "__main__":',
                'if __name=="main__":',
            ]

            # checking different types of main_names in source file
            for main_name in main_names:
                if main_name in content and self.func_name is not None:
                    for _main_name in main_names:
                        if _main_name in content:
                            content = _main_name.join(content.split(_main_name)[:-1])
                            break  # Only allow one option

                    func_name = "def " + self.func_name
                    parts = content.split(func_name)

                    # more than once the given function is present in source file raises value error.
                    if len(parts) > 2:
                        raise ValueError(f"'{func_name}' occurs more than once in file. Cant convert!")

                    # if passing is used in the source file itself then it removes passing \
                    # import statement in the source file.
                    if 'from file_convertor_passing import passing' in parts[0]:
                        parts[0] = parts[0].replace('from file_convertor_passing import passing', "")
                    content_out, part_to_convert = parts

                    arguments = part_to_convert[:part_to_convert.find("):")]
                    arguments = arguments.replace("(", "").replace("\n", "").replace("\s", "").split(",")
                    arguments = [arg.replace("=", " = ").strip() for arg in arguments]
                    rest = part_to_convert[part_to_convert.find("):") + 2:]

                    # If docstrings argument is True, it removes the docstrings of the given function.
                    if '"""' in rest and self.docstrings == True:
                        rest_lines = rest.split('"""')
                        rest_lines[1] = rest_lines[1].replace(rest_lines[1], "\n")
                        rest_lines = rest_lines[2].split('\n')

                    else:
                        rest_lines = rest.split('\n')

                    for line in arguments:
                        content_out += line + "\n"
                    for line in rest_lines:
                        # checking for return statement
                        if "return" in line[4:]:
                            content_out += line[4:].replace("return ", "") + '\n'
                        else:
                            content_out += line[4:] + '\n'

                    plain_file = os.path.dirname(__file__) + "/file_convertor_results" + \
                                 '/' + self.filename.split('.')[0] + '/' + self.filename.split('.')[0] + '_plain.py'
                    with open(plain_file, "w+") as file:
                        file.write(content_out)
                else:
                    pass

    # Method to convert python source file to Markdown and Jupyter notebook.
    def py_2_md_and_nb(self):

        if "/" in self.filename:
            # checking the source file is converted in "convert method" or not.
            if os.path.exists(os.path.dirname(__file__) + "/file_convertor_results" + \
                              '/' + self.filename.split('/')[-1].split('.')[0] + '/' +
                              self.filename.split('/')[-1].split('.')[0] + '_plain.py'):

                self.filename = os.path.dirname(__file__) + "/file_convertor_results" + \
                                '/' + self.filename.split('/')[-1].split('.')[0] + '/' + \
                                self.filename.split('/')[-1].split('.')[0] + '_plain.py'

                md_file = open(
                    os.path.dirname(__file__) + "/file_convertor_results" + \
                    '/' + self.filename.split('/')[-1].split('.')[0].split('_plain')[0] + '/' +
                    self.filename.split('/')[
                        -1].split('.')[0] + '.md', 'w')
                out_file = open(os.path.dirname(__file__) + "/file_convertor_results" + \
                                '/' + self.filename.split('/')[-1].split('.')[0].split('_plain')[0] + '/' +
                                self.filename.split('/')[
                                    -1].split('.')[0] + '.ipynb', "w",
                                encoding="utf-8")

            else:

                self.filename = self.filename
                md_file = open(
                    os.path.dirname(__file__) + "/file_convertor_results" + \
                    '/' + self.filename.split('/')[-1].split('.')[0] + '/' +
                    self.filename.split('/')[-1].split('.')[
                        0] + '.md', 'w')
                out_file = open(os.path.dirname(__file__) + "/file_convertor_results" + \
                                '/' + self.filename.split('/')[-1].split('.')[0] + '/' +
                                self.filename.split('/')[-1].split('.')[0] + '.ipynb', "w",
                                encoding="utf-8")
            # final jupyter notebook
            final = {}
            # jupyter notebook each cell data
            cells = []

            # opening json templates for the jupyter notebook format.
            with open(os.path.dirname(__file__) + "/templates/code.json", encoding="utf-8") as code_file:
                CODE = json.load(code_file)
            with open(os.path.dirname(__file__) + "/templates/markdown.json", encoding="utf-8") as markdown_file:
                MARKDOWN = json.load(markdown_file)
            with open(os.path.dirname(__file__) + "/templates/metadata.json", encoding="utf-8") as metadata_file:
                MISC = json.load(metadata_file)
            source_file = open(self.filename, 'r')

            source_list = []
            for lines in source_file:
                source_list.append(lines)
            code_return_index = [-1]
            text_return_index = [-1]
            text = []
            code = []
            for index, line in enumerate(source_list):

                if line.startswith("#") and index > text_return_index[-1]:
                    for text_line in range(index, len(source_list)):
                        if source_list[text_line].startswith("#"):
                            text.append(source_list[text_line].replace("#", "", 1))

                        if not source_list[text_line].startswith("#"):
                            break
                        text_return_index.append(text_line)
                    if len(text) > 0:
                        md_file.write("".join(text))
                        MARKDOWN['source'] = "".join(text)
                        cells.append(dict(MARKDOWN))
                        text.clear()
                elif line == '\n' or len(line) == 0:
                    pass
                else:

                    if index > code_return_index[-1]:
                        for code_line in range(index, len(source_list)):

                            if source_list[code_line].startswith('#'):
                                break
                            code_return_index.append(code_line)
                            code.append(source_list[code_line])
                    if len(code) > 0:
                        script = "".join(code)
                        CODE['source'] = script
                        cells.append(dict(CODE))
                        md_file.write(''.join("```" + "python" + "\n" + script + "```" + "\n"))
                        code.clear()

            md_file.close()

            print("Successfully converted to Markdown and saved at: {}".format(
                os.path.join(
                    os.path.dirname(__file__), pathlib.Path(self.filename.split('/')[-1].split('.')[0] + '.md '))))
            final["cells"] = cells
            final.update(MISC)
            json.dump(final, out_file, indent=4, ensure_ascii=False)
            print("Successfully converted to Jupyter_Notebook and saved at: {}".format(os.path.join(
                os.path.dirname(__file__), pathlib.Path(self.filename.split('/')[-1].split('.')[0] + '.ipynb '))))
            return [
                os.path.join(os.path.dirname(__file__), pathlib.Path(self.filename.split('/')[-1].split('.')[0] + '.md ')),
                os.path.join(os.path.dirname(__file__), pathlib.Path(self.filename.split('/')[-1].split('.')[0] + '.ipynb '))
            ]
        else:
            # checking the source file is converted in "convert method" or not.
            if os.path.exists(os.path.dirname(__file__) + "/file_convertor_results" + \
                              '/' + self.filename.split('.')[0] + '/' +
                              self.filename.split('.')[0] + '_plain.py'):

                self.filename = os.path.dirname(__file__) + "/file_convertor_results" + \
                                '/' + self.filename.split('.')[0] + '/' + \
                                self.filename.split('.')[0] + '_plain.py'

                md_file = open(
                    os.path.dirname(__file__) + "/file_convertor_results" + \
                    '/' + self.filename.split('/')[-1].split('.')[0].split('_plain')[0] + '/' +
                    self.filename.split('/')[
                        -1].split('.')[0] + '.md', 'w')
                out_file = open(os.path.dirname(__file__) + "/file_convertor_results" + \
                                '/' + self.filename.split('/')[-1].split('.')[0].split('_plain')[0] + '/' +
                                self.filename.split('/')[
                                    -1].split('.')[0] + '.ipynb', "w",
                                encoding="utf-8")

            else:

                self.filename = self.filename
                md_file = open(
                    os.path.dirname(__file__) + "/file_convertor_results" + \
                    '/' + self.filename.split('.')[0] + '/' +
                    self.filename.split('.')[
                        0] + '.md', 'w')
                out_file = open(os.path.dirname(__file__) + "/file_convertor_results" + \
                                '/' + self.filename.split('.')[0] + '/' +
                                self.filename.split('.')[0] + '.ipynb', "w",
                                encoding="utf-8")
            # final jupyter notebook
            final = {}
            # jupyter notebook each cell data
            cells = []

            # opening json templates for the jupyter notebook format.
            with open(os.path.dirname(__file__) + "/templates/code.json", encoding="utf-8") as code_file:
                CODE = json.load(code_file)
            with open(os.path.dirname(__file__) + "/templates/markdown.json", encoding="utf-8") as markdown_file:
                MARKDOWN = json.load(markdown_file)
            with open(os.path.dirname(__file__) + "/templates/metadata.json", encoding="utf-8") as metadata_file:
                MISC = json.load(metadata_file)
            source_file = open(self.filename, 'r')

            source_list = []
            for lines in source_file:
                source_list.append(lines)
            code_return_index = [-1]
            text_return_index = [-1]
            text = []
            code = []
            for index, line in enumerate(source_list):

                if line.startswith("#") and index > text_return_index[-1]:
                    for text_line in range(index, len(source_list)):
                        if source_list[text_line].startswith("#"):
                            text.append(source_list[text_line].replace("#", "", 1))

                        if not source_list[text_line].startswith("#"):
                            break
                        text_return_index.append(text_line)
                    if len(text) > 0:
                        md_file.write("".join(text))
                        MARKDOWN['source'] = "".join(text)
                        cells.append(dict(MARKDOWN))
                        text.clear()
                elif line == '\n' or len(line) == 0:
                    pass
                else:

                    if index > code_return_index[-1]:
                        for code_line in range(index, len(source_list)):

                            if source_list[code_line].startswith('#'):
                                break
                            code_return_index.append(code_line)
                            code.append(source_list[code_line])
                    if len(code) > 0:
                        script = "".join(code)
                        CODE['source'] = script
                        cells.append(dict(CODE))
                        md_file.write(''.join("```" + "python" + "\n" + script + "```" + "\n"))
                        code.clear()

            md_file.close()

            print("Successfully converted to Markdown and saved at: {}".format(
                os.path.join(os.path.dirname(__file__), pathlib.Path(self.filename.split('.')[0] + '.md '))))
            final["cells"] = cells
            final.update(MISC)
            json.dump(final, out_file, indent=4, ensure_ascii=False)
            print("Successfully converted to Jupyter_Notebook and saved at: {}".format(os.path.join(
                os.path.dirname(__file__), pathlib.Path(self.filename.split('.')[0] + '.ipynb '))))
            return [
                os.path.join(os.path.dirname(__file__), pathlib.Path(self.filename.split('.')[0] + '.md ')),
                os.path.join(os.path.dirname(__file__), pathlib.Path(self.filename.split('.')[0] + '.ipynb '))
            ]


# function for collecting config input and run according to it, before executing the script.
def main():
    argv = sys.argv
    if ".toml" not in argv[-1]:
        raise TypeError("only toml files are accepted")
    if "--config=" not in "".join(argv[1:]) or ".toml" not in "".join(argv[1:]):
        raise ValueError("configuration file '.toml' is expected")
    file_name = "".join(argv[1:]).replace("--config=", "")
    with open(file_name, "r") as file:
        data = toml.load(file)

    if "ExampleFile" not in data:
        raise KeyError("Given toml-config contains no key 'ExampleFile'")
    outputs = []
    file_configs = data["ExampleFile"]

    for file_config in file_configs:
        converter = PythonFileConverter(**file_config)
        outputs.extend(converter.run())
    print("\n\n Files paths of all converted files: \n", outputs)


if __name__ == "__main__":
    sys.argv = ["", "--config=config/test.toml"]
    main()
