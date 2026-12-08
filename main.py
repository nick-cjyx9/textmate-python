# recreational programming on Dec.7 2026, Nick
# simple syntax highlighter supporting textmate grammar

import json
import re
from dataclasses import dataclass


@dataclass
class Token:
  text: str
  scopes: list

  def __repr__(self):
    return self.__dict__.__repr__()


@dataclass
class Tag:
  span: tuple
  scope: str


class RawGrammar:
  def __init__(self, grammar):
    try:
      # required
      self.grammar = grammar
      self.name = grammar["name"]
      self.scopeName = grammar["scopeName"]
      self.patterns = grammar["patterns"]
      # optional
      self.repository = grammar.get("repository", {})
      self.fileTypes = grammar.get("fileTypes", [])
      self.foldingStartMarker = grammar.get("foldingStartMarker", "")
      self.foldingStopMarker = grammar.get("foldingStopMarker", "")
    except KeyError as e:
      print("Invalid grammar file", e)

  def tokenizeLine(self, line: str, ruleStack: list | None = None):
    # todo: supporting ruleStack (begin, end...)
    tokens = []
    tags = []
    for pattern in self.patterns:
      try:
        # tag the line
        r = re.compile(pattern["match"])
        it = r.finditer(line)
        for m in it:
          tags.append(
            Tag(
              span=m.span(),
              scope=pattern.get("name", ""),
            )
          )
          if pattern.get("captures"):
            for group, capture in pattern["captures"].items():
              try:
                group_index = int(group)
                group_span = m.span(group_index)
                tags.append(
                  Tag(
                    span=group_span,
                    scope=capture.get("name", ""),
                  )
                )
              except IndexError:
                print(f"Invalid capture group {group} in pattern {pattern['match']}")
      except KeyError:
        print("Invalid pattern, missing 'match' key")
        continue
      except re.error as e:
        print(f"Invalid regex pattern: {pattern['match']}, error: {e}")
        continue

    # gen tokens from tags
    # 大概是个扫描线算法 https://oi-wiki.org/geometry/scanning/
    tags.sort(key=lambda x: x.span[0])
    # hello world!
    # aaaaa bbbbbb
    #            c
    # [a(0,5), b(6,12), bc(11,12)]
    boundaries = set()
    boundaries.add(0)
    for tag in tags:
      boundaries.add(tag.span[0])
      boundaries.add(tag.span[1])
    boundaries.add(len(line))
    boundaries = list(boundaries)
    for i in range(len(boundaries) - 1):
      st, ed = boundaries[i], boundaries[i + 1]
      token_text = line[st:ed]
      token_scopes = [self.scopeName]
      for tag in tags:
        if st >= tag.span[0] and ed <= tag.span[1]:
          token_scopes.append(tag.scope)
      tokens.append(Token(text=token_text, scopes=token_scopes))
    return tokens


class Tokenizer:
  def __init__(self):
    self.grammars = {}

  def register(self, grammar: RawGrammar):
    self.grammars[grammar.name] = grammar

  def tokenize(self, text: str, grammar_name: str):
    if grammar_name not in self.grammars:
      print(f"Grammer {grammar_name} not registered")
      return
    grammar = self.grammars[grammar_name]
    tokens = []
    for line in text.splitlines():
      tokens.append(grammar.tokenizeLine(line))
    return tokens


tk = Tokenizer()

with open("./grammars/hello.json", "r") as r:
  grammar_hello = json.load(r)
  tk.register(RawGrammar(grammar_hello))

t = tk.tokenize(
  """hello world!""",
  "hello",
)
print(t)
