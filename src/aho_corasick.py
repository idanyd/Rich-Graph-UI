from typing import List, Set


class AhoCorasickNode:
    def __init__(self):
        self.children = {}
        self.fail = None
        self.output = []


class AhoCorasick:
    def __init__(self):
        self.root = AhoCorasickNode()

    def add_pattern(self, pattern: str):
        """Add a pattern to the trie"""
        node = self.root
        for char in pattern:
            if char not in node.children:
                node.children[char] = AhoCorasickNode()
            node = node.children[char]
        node.output.append(pattern)

    def build_failure_links(self):
        """Build failure links for the automaton"""
        from collections import deque

        queue = deque()

        # Initialize fail links for level 1
        for child in self.root.children.values():
            child.fail = self.root
            queue.append(child)

        # BFS to build fail links
        while queue:
            node = queue.popleft()

            for char, child in node.children.items():
                queue.append(child)
                fail_node = node.fail

                while fail_node and char not in fail_node.children:
                    fail_node = fail_node.fail

                child.fail = (
                    fail_node.children[char] if fail_node else self.root
                )
                child.output.extend(child.fail.output)

    def find_suffix_match(self, text: str) -> str:
        """Find if text ends with any pattern and return the matching footer"""
        node = self.root

        for char in text:
            while node and char not in node.children:
                node = node.fail

            node = node.children[char] if node else self.root

        # Check if we ended at a node with output and if it matches as suffix
        for pattern in node.output:
            if text.endswith(pattern):
                return pattern

        return ""


def remove_footers(strings: List[str], footers: Set[str]) -> List[str]:
    """
    Remove footers from strings efficiently using Aho-Corasick algorithm.

    Args:
        strings: List of strings to process
        footers: Set of footer strings to remove

    Returns:
        List of cleaned strings with footers removed
    """
    if not footers:
        return strings

    # Build Aho-Corasick automaton
    ac = AhoCorasick()
    for footer in footers:
        ac.add_pattern(footer)
    ac.build_failure_links()

    # Process each string
    result = []
    for s in strings:
        match = ac.find_suffix_match(s)
        if match:
            result.append(s[: -len(match)])
        else:
            result.append(s)

    return result


# Example usage
if __name__ == "__main__":
    # Test data
    strings = [
        "Hello World!",
        "This is a test message.txt",
        "Another string here",
        "Email signature--John Doe",
        "No footer here",
        "Document.pdf",
    ]

    footers = {".txt", ".pdf", "--John Doe"}

    # Remove footers
    cleaned = remove_footers(strings, footers)

    # Display results
    print("Original strings:")
    for s in strings:
        print(f"  '{s}'")

    print("\nFooters to remove:")
    for footer in footers:
        print(f"  '{footer}'")

    print("\nCleaned strings:")
    for s in cleaned:
        print(f"  '{s}'")

    print("\nComparison:")
    for orig, clean in zip(strings, cleaned):
        if orig != clean:
            print(f"  '{orig}' -> '{clean}'")
