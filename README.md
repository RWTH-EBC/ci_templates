# ExampleFileConverter

Convert a python example to markdown and jupyter notebook.

For clear conversion stick to markdown tags followed by '#' in the comments of python file.
### Example:
```python
# Required libraries
import pandas as pd 

# #### Read the csv file:
file = pd.read_csv(examplefile)
```
This above example will convert to the following:

### As Markdown file and Jupyter notebook:
Required libraries
```python
import pandas as pd 
```
#### Read the csv file:
```python
file = pd.read_csv(examplefile)
```
## Config file:
This is the toml file which contains input attributes to the class PythonFileConverter.
There are three input attributes:
- **filename =** The source file name or file path which has to be converted.
- **func_name =(optional)** The function name in the source file which has to be converted as plain. By default it is None. This option should be considered only if the python code contains, `if __name__ == "__main__":` like statement.
- **docstrings =(optional)** This option should be considered if the above option is considered. By default it is True. If True, doc_strings of the func_name method will printed as well to show the user which arguments to specify.
- **md_path =(optional)**: Path where the Markdown result shall be stored. If None, Path of the filename will be used.
- **ipynb_path =(optional)**: Path where the Jupyter notebook result shall be stored. If None, Path of the filename will be used.

### Example structure of the Config file:
```toml
[[ExampleFile]]
# Add the path of where data is
filename = "examples/e3_dymola_example.py"
func_name = "main"
docstrings = true

[[ExampleFile]]
filename = "examples/teaser_example.py"
func_name = "example_generate_archetype"
docstrings = true
md_path = "examples/docs"
ipynb_path = "examples/jupyter_notebooks"
```
## Usage:
```cmd
(python_envinorment)c:\<path>\python file_convertor_passing.py --config = <toml_file_path>
```

## Results:
Converted result files are stored in the **file_convertor_results** directory which will be created automatically after the execution of the above command.
- Result directory is created in the same directory where the **file_convertor_passing.py** file is present.
