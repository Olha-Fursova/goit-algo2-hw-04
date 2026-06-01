from trie import Trie

class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str) or not pattern:
            raise TypeError(f"Illegal argument for input: pattern = {pattern} must be a non-empty string")

        count = 0

        def dfs(node, current_word):
            nonlocal count

            if node.value is not None:
                if current_word.endswith(pattern):
                    count += 1

            for char, child in node.children.items():
                dfs(child, current_word + char)

        dfs(self.root, "")
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str) or not prefix:
            raise TypeError(f"Illegal argument for input: prefix = {prefix} must be a non-empty string")

        current = self.root

        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]

        return True


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat
    assert trie.count_words_with_suffix("xyz") == 0 # word doesn't exist

    # Перевірка наявності префікса
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True  # banana
    assert trie.has_prefix("ca") == True  # cat
    assert trie.has_prefix("appl") == True 
    assert trie.has_prefix("applications") == False # перевірка роботи алгоритму з довгими префіксами

    # Додаткова перевірка роботи алгоритму на обробку помилок при невірному інпуті
    try:
        trie.count_words_with_suffix(123)
    except TypeError:
        pass
    else:
        assert False

    try:
        trie.has_prefix(123)
    except TypeError:
        pass
    else:
        assert False

    print("All tests passed!")