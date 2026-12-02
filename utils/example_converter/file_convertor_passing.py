import json
import pathlib
import os
import toml
import sys
import uuid
import logging

logger = logging.getLogger(__name__)


class PythonFileConverter:

    _code = {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": []
    }

    _markdown = {
        "cell_type": "markdown",
        "metadata": {},
        "source": []
    }
    _misc = {
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.6.4"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    def __init__(self,
                 filename: str,
                 func_name: str = None,
                 docstrings: bool = False,
                 md_path: str = None,
                 ipynb_path: str = None,
                 ):
        """
        Arguments of the PythonFileConvertor class:
        :param str filename:
             Source file with ".py" extension, which will be convert to Markdown and Jupyter notebook.
        :param str func_name:
             Function name in source file which is to be removed and keep the content of the function as it is.
             Function name method is converted to plain format.
        :param bool docstrings: optional
             If True, doc_strings of the func_name method will printed 
             as well to show the user which arguments to specify.
        :param str md_path:
             Path where the Markdown result shall be stored.
             If None, Path of the filename will be used.
        :param str ipynb_path:
             Path where the Jupyter notebook result shall be stored.
             If None, Path of the filename will be used.
        """
        check_ist = ['.py']
        self.filename = pathlib.Path(filename).absolute()
        if md_path is None:
            md_path = self.filename.parent
        if ipynb_path is None:
            ipynb_path = self.filename.parent
        self.filename_md = pathlib.Path(md_path).joinpath(self.filename.stem + ".md").absolute()
        self.filename_ipynb = pathlib.Path(ipynb_path).joinpath(self.filename.stem + ".ipynb").absolute()
        self.func_name = func_name
        self.docstrings = docstrings
        self._delete_later = False

        # checks the file extension and if not supported raises the exception error
        if self.filename.suffix not in check_ist:
            raise ValueError(f'File extension not supported: '
                             f'Supported are: {" ,".join(check_ist)}')
        # structure or process of the file convertor
        for file in [self.filename_md, self.filename_ipynb]:
            os.makedirs(file.parent, exist_ok=True)

    def run(self):
        self.convert_to_python_plain_format()
        return self.py_2_md_and_nb()

    # This method converts the "if __name__=='__main'" contain python file to normal format which is executable in \
    # jupyter notebook.
    def convert_to_python_plain_format(self):
        with open(self.filename, "r") as file:
            content = file.read()

        # Split for main options
        main_names = [
            "if __name__ == '__main__':",
            "if __name__=='__main__':",
            'if __name__ == "__main__":',
            'if __name__=="__main__":',
        ]
        count = 0
        loc = None
        for idx, _main_name in enumerate(main_names):
            if _main_name in content:
                loc = idx
                count += 1
        if count > 1:
            raise TypeError("Given file contains multiple `if __name__ == '__main__'` sections. "
                            "Cant convert.")
        if loc is not None:
            content = main_names[loc].join(content.split(main_names[loc])[:-1])

        # checking different types of main_names in source file
        if self.func_name is None:
            self._delete_later = False
            return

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
        docstring_in_func_name = '"""' in rest.split("\n")[1]
        if not docstring_in_func_name and self.docstrings:
            raise ValueError(f"Docstring is not in first line after `{func_name}`")
        if docstring_in_func_name:
            rest_lines = rest.split('"""')
            if self.docstrings:
                docstring_lines = rest_lines[1].split("\n")
                doc_code = ""
                for doc_line in docstring_lines:
                    if doc_line.startswith("    "):
                        doc_line = doc_line[4:]
                    doc_code += doc_line + "\n"
                content_out += "# Please define the missing TODOs in the section below according to the docstrings.\n"
                content_out += '"""\n%s\n"""\n' % doc_code.strip("\n")
            rest_lines = '"""'.join(rest_lines[2:]).split('\n')  # In case multiple dosctrings are in the script
        else:
            rest_lines = rest.split("\n")
        if self.docstrings:
            for line in arguments:
                if "=" not in line:
                    line = line + ' = "TODO: Add a valid input according to the docstring above"'
                content_out += line + "\n"
        for line in rest_lines:
            # checking for return statement
            if line.lstrip().startswith("return "):
                # Skip return, makes no sense in jupyter notebook and md
                pass
            else:
                content_out += line[4:] + '\n'

        plain_file = self.filename.parent.joinpath(self.filename.stem + f"_plain_{uuid.uuid4()}.py")
        with open(plain_file, "w+") as file:
            file.write(content_out)
        self._delete_later = True
        self.filename = plain_file

    # Method to convert python source file to Markdown and Jupyter notebook.
    def py_2_md_and_nb(self):
        md_file = open(self.filename_md, 'w')
        out_file = open(self.filename_ipynb, "w", encoding="utf-8")

        # final jupyter notebook
        final = {}
        # jupyter notebook each cell data
        cells = []

        with open(self.filename, 'r') as f:
            source_list = []
            for lines in f:
                source_list.append(lines)
        code_return_index = [-1]
        text_return_index = [-1]
        text = []
        code = []
        for index, line in enumerate(source_list):

            if line.startswith("#") and index > text_return_index[-1]:
                for text_line in range(index, len(source_list)):
                    if source_list[text_line].startswith("# "):
                        text.append(source_list[text_line].replace("# ", "", 1))
                    elif source_list[text_line].startswith("#"):
                        text.append(source_list[text_line].replace("#", "", 1))

                    if not source_list[text_line].startswith("#"):
                        break
                    text_return_index.append(text_line)
                if len(text) > 0:
                    md_file.write("\n" + "".join(text))
                    md_dict = self._markdown.copy()
                    md_dict['source'] = "".join(text)
                    cells.append(md_dict)
                    text.clear()
            elif line.strip() == '\n' or len(line.strip()) == 0:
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
                    script = script.strip("\n") + "\n"
                    _code = self._code.copy()
                    _code['source'] = script
                    cells.append(_code)
                    md_file.write("\n" + ''.join("```" + "python" + "\n" + script + "```" + "\n"))
                    code.clear()

        md_file.close()

        logger.info("Successfully converted to Markdown and saved at: {}".format(str(self.filename_ipynb)))
        final["cells"] = cells
        final.update(self._misc)
        json.dump(final, out_file, indent=4, ensure_ascii=False)
        out_file.close()
        logger.info("Successfully converted to Jupyter_Notebook and saved at: {}".format(str(self.filename_ipynb)))
        if self._delete_later:
            os.remove(self.filename)
        return [self.filename_md, self.filename_ipynb]


# function for collecting config input and run according to it, before executing the script.
def main():
    logging.basicConfig(level=logging.INFO)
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
    for file in outputs:
        os.system(f"git add {file}")
        logger.info(f"Added file {file} to git.")


if __name__ == "__main__":
    main()
    
