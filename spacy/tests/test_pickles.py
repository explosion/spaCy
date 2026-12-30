import pickle

import numpy
import pytest
import srsly

from spacy.attrs import NORM
from spacy.lang.en import English
from spacy.pipeline._edit_tree_internals.edit_trees import EditTrees
from spacy.strings import StringStore
from spacy.tokens import Doc, DocBin
from spacy.vectors import Vectors
from spacy.vocab import Vocab


@pytest.mark.parametrize("text1,text2", [("hello", "bye")])
def test_pickle_string_store(text1, text2):
    stringstore = StringStore()
    store1 = stringstore[text1]
    store2 = stringstore[text2]
    data = srsly.pickle_dumps(stringstore, protocol=-1)
    unpickled = srsly.pickle_loads(data)
    assert unpickled[text1] == store1
    assert unpickled[text2] == store2
    assert len(stringstore) == len(unpickled)


@pytest.mark.parametrize("text1,text2", [("dog", "cat")])
def test_pickle_vocab(text1, text2):
    vocab = Vocab(
        lex_attr_getters={int(NORM): lambda string: string[:-1]},
        get_noun_chunks=English.Defaults.syntax_iterators.get("noun_chunks"),
    )
    vocab.set_vector("dog", numpy.ones((5,), dtype="f"))
    lex1 = vocab[text1]
    lex2 = vocab[text2]
    assert lex1.norm_ == text1[:-1]
    assert lex2.norm_ == text2[:-1]
    data = srsly.pickle_dumps(vocab)
    unpickled = srsly.pickle_loads(data)
    assert unpickled[text1].orth == lex1.orth
    assert unpickled[text2].orth == lex2.orth
    assert unpickled[text1].norm == lex1.norm
    assert unpickled[text2].norm == lex2.norm
    assert unpickled[text1].norm != unpickled[text2].norm
    assert unpickled.vectors is not None
    assert unpickled.get_noun_chunks is not None
    assert list(vocab["dog"].vector) == [1.0, 1.0, 1.0, 1.0, 1.0]


def test_pickle_doc(en_vocab):
    words = ["a", "b", "c"]
    deps = ["dep"] * len(words)
    heads = [0] * len(words)
    doc = Doc(
        en_vocab,
        words=words,
        deps=deps,
        heads=heads,
    )
    data = srsly.pickle_dumps(doc)
    unpickled = srsly.pickle_loads(data)
    assert [t.text for t in unpickled] == words
    assert [t.dep_ for t in unpickled] == deps
    assert [t.head.i for t in unpickled] == heads
    assert list(doc.noun_chunks) == []


def _roundtrip_oob(obj, min_buffers=1):
    buffers = []
    data = pickle.dumps(obj, protocol=5, buffer_callback=buffers.append)
    assert len(buffers) >= min_buffers
    unpickled = pickle.loads(data, buffers=buffers)
    # Also verify roundtrip with raw bytes buffers (as over-the-wire transports do)
    raw_buffers = [bytes(buf) for buf in buffers]
    unpickled_raw = pickle.loads(data, buffers=raw_buffers)
    return unpickled, unpickled_raw


@pytest.mark.issue(5472)
def test_issue5472_vectors():
    vectors = Vectors(data=numpy.ones((3, 5), dtype="f"), keys=["a", "b", "c"])
    unpickled, unpickled_raw = _roundtrip_oob(vectors)
    assert numpy.array_equal(unpickled.data, vectors.data)
    assert numpy.array_equal(unpickled_raw.data, vectors.data)
    assert unpickled.to_bytes() == vectors.to_bytes()
    # Protocol 4 and protocol 5 without buffer_callback should also work
    assert pickle.loads(pickle.dumps(vectors, protocol=4)).to_bytes() == vectors.to_bytes()
    assert pickle.loads(pickle.dumps(vectors, protocol=5)).to_bytes() == vectors.to_bytes()


@pytest.mark.issue(5472)
def test_issue5472_vocab():
    vocab = Vocab(
        lex_attr_getters={int(NORM): lambda string: string[:-1]},
        get_noun_chunks=English.Defaults.syntax_iterators.get("noun_chunks"),
    )
    vocab.set_vector("dog", numpy.ones((5,), dtype="f"))
    unpickled, unpickled_raw = _roundtrip_oob(vocab, min_buffers=2)
    assert unpickled.to_bytes() == vocab.to_bytes()
    assert unpickled_raw.to_bytes() == vocab.to_bytes()
    assert unpickled["dog"].norm_ == "do"
    assert pickle.loads(pickle.dumps(vocab, protocol=4)).to_bytes() == vocab.to_bytes()
    assert pickle.loads(pickle.dumps(vocab, protocol=5)).to_bytes() == vocab.to_bytes()


@pytest.mark.issue(5472)
def test_issue5472_doc(en_vocab):
    words = ["a", "b", "c"]
    deps = ["dep"] * len(words)
    heads = [0] * len(words)
    doc = Doc(en_vocab, words=words, deps=deps, heads=heads)
    doc.user_data["key"] = "value"
    unpickled, unpickled_raw = _roundtrip_oob(doc, min_buffers=4)
    for res in (unpickled, unpickled_raw):
        assert [t.text for t in res] == words
        assert [t.dep_ for t in res] == deps
        assert [t.head.i for t in res] == heads
        assert res.user_data["key"] == "value"
    assert [t.text for t in pickle.loads(pickle.dumps(doc, protocol=4))] == words
    assert [t.text for t in pickle.loads(pickle.dumps(doc, protocol=5))] == words


@pytest.mark.issue(5472)
def test_issue5472_docbin(en_vocab):
    doc = Doc(en_vocab, words=["hello", "world"])
    doc_bin = DocBin(docs=[doc])
    unpickled, unpickled_raw = _roundtrip_oob(doc_bin)
    assert [t.text for t in list(unpickled.get_docs(en_vocab))[0]] == ["hello", "world"]
    assert [t.text for t in list(unpickled_raw.get_docs(en_vocab))[0]] == ["hello", "world"]
    assert unpickled.to_bytes() == doc_bin.to_bytes()
    assert pickle.loads(pickle.dumps(doc_bin, protocol=4)).to_bytes() == doc_bin.to_bytes()
    assert pickle.loads(pickle.dumps(doc_bin, protocol=5)).to_bytes() == doc_bin.to_bytes()


@pytest.mark.issue(5472)
def test_issue5472_edit_trees():
    strings = StringStore()
    trees = EditTrees(strings)
    trees.add("running", "run")
    trees.add("walked", "walk")
    unpickled, unpickled_raw = _roundtrip_oob(trees)
    assert unpickled.to_bytes() == trees.to_bytes()
    assert unpickled_raw.to_bytes() == trees.to_bytes()
    assert len(unpickled) == len(trees)
    assert pickle.loads(pickle.dumps(trees, protocol=4)).to_bytes() == trees.to_bytes()
    assert pickle.loads(pickle.dumps(trees, protocol=5)).to_bytes() == trees.to_bytes()
