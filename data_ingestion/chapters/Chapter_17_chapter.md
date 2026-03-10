**Chapter 17: Tokenization of Text**

## 17.1 Introduction to Tokenization

Tokenization is a fundamental step in natural language processing (NLP) that involves splitting a given text into individual tokens, where tokens are defined as words, punctuation marks, and special characters. The goal of tokenization is to break down the text into smaller units that can be further analyzed and processed.

## 17.2 Initial Tokenization

The initial tokenization splits the text into tokens based on white spaces. This is achieved using the regular expression (RE) `split()` function with the separator `re.split(r'\s+', text)`. The resulting list includes white spaces as separate tokens.

### 17.2.1 Limitations of Initial Tokenization

However, the initial tokenization approach has limitations, as it does not account for other special characters such as commas, periods, and quotation marks. To address this limitation, a modified tokenization scheme is introduced.

## 17.3 Modification of Tokenization

The speaker introduces a new approach, where the text is split on all special characters, including:

* Punctuation marks: comma, full stop, colon, semicolon, question mark, underscore, exclamation mark
* Quotation marks: single and double quotes
* Brackets: square and curly brackets
* Slash: forward and backward slash

This modified tokenization scheme uses a regular expression library to achieve the desired splitting.

## 17.4 Removal of Whitespace Tokens

To remove whitespace tokens from the list of tokens, the speaker introduces a function called `item_dot_script` that scans through the tokens and returns `True` if a token is not a whitespace character and `False` otherwise.

## 17.5 Applying Tokenization to Entire Dataset

The speaker applies the same tokenization commands to the entire dataset, using the `RE` library to split the text into individual tokens. The speaker defines a variable called `pre_process` as a list containing all the tokens of the entire essay.

## 17.6 Using RE Library

The speaker uses the `RE` library to split the text into individual tokens, using the `split` function with the `slash_s` argument. This argument splits the text on whitespace characters.

## 17.7 Tokenization Example

The speaker provides an example of tokenizing a sentence: "world. This is a test." The sentence is split into individual tokens, including words, punctuation marks, and special characters.

## 17.8 Tokenization Scheme

The speaker describes a tokenization scheme using regular expressions (RE) to split text into individual tokens. The scheme is based on the RE `split()` function, which splits a string into a list of substrings based on a specified separator.

## 17.9 Final Tokenization Scheme

The final tokenization scheme includes the following modifications:

* Splitting on white spaces, commas, and periods using `re.split(r'[,\.]+', text)`
* Removing white spaces from the resulting list using a loop and the `isspace()` function
* Including additional special characters (e.g. question marks, quotation marks, double dashes) as separate tokens by adding them to the list of separators in the RE `split()` function.

The final tokenization scheme is represented by the following two lines of code:
```python
tokens = re.split(r'[,\.]+', text)
tokens = [item for item in tokens if not item.isspace()]
```

## 17.10 Tokenization Progress Update

The tokenizer has been successfully applied to the entire short story, which serves as the input data. The process involves counting all instances of "are" as tokens, as previously specified. This step has been completed, and the focus is now shifting to the next phase.