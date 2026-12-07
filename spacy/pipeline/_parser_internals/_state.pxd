cimport libcpp
from cpython.exc cimport PyErr_CheckSignals, PyErr_SetFromErrno
from libc.stdint cimport uint32_t, uint64_t
from libc.stdlib cimport calloc, free
from libc.string cimport memcpy, memset
from libcpp.vector cimport vector
from murmurhash.mrmr cimport hash64

from ...attrs cimport IS_SPACE
from ...lexeme cimport Lexeme
from ...structs cimport SpanC, TokenC
from ...typedefs cimport attr_t
from ...vocab cimport EMPTY_LEXEME


cdef inline bint is_space_token(const TokenC* token) noexcept nogil:
    return Lexeme.c_check_flag(token.lex, IS_SPACE)

cdef struct ArcC:
    int head
    int child
    attr_t label


cdef cppclass StateC:
    # The arcs are kept in flat per-token arrays, so that copying a state (as
    # the beam does for every transition) is a few memcpy calls. Each child
    # has one head and label. The children of each head are kept in two
    # linked lists, one per side, from the most recently attached child
    # (_last_left/_last_right) back through _prev_sib.
    int* _heads
    attr_t* _labels
    int* _prev_sib
    int* _last_left
    int* _last_right
    int* _n_left
    int* _n_right
    unsigned char* _sent_starts
    const TokenC* _sent
    vector[int] _stack
    vector[int] _rebuffer
    vector[SpanC] _ents
    vector[libcpp.bool] _unshiftable
    TokenC _empty_token
    int length
    int offset
    int _b_i

    inline __init__(const TokenC* sent, int length) noexcept nogil:
        this._sent = sent
        # calloc(0, ...) may return NULL, so allocate at least one item
        cdef int n = length if length >= 1 else 1
        this._heads = <int*>calloc(n, sizeof(int))
        this._labels = <attr_t*>calloc(n, sizeof(attr_t))
        this._prev_sib = <int*>calloc(n, sizeof(int))
        this._last_left = <int*>calloc(n, sizeof(int))
        this._last_right = <int*>calloc(n, sizeof(int))
        this._n_left = <int*>calloc(n, sizeof(int))
        this._n_right = <int*>calloc(n, sizeof(int))
        this._sent_starts = <unsigned char*>calloc(n, sizeof(unsigned char))
        if not (this._sent and this._heads and this._labels and this._prev_sib
                and this._last_left and this._last_right and this._n_left
                and this._n_right and this._sent_starts):
            with gil:
                PyErr_SetFromErrno(MemoryError)
                PyErr_CheckSignals()
        this.offset = 0
        this.length = length
        this._b_i = 0
        for i in range(length):
            this._heads[i] = -1
            this._prev_sib[i] = -1
            this._last_left[i] = -1
            this._last_right[i] = -1
            this._unshiftable.push_back(0)
        memset(&this._empty_token, 0, sizeof(TokenC))
        this._empty_token.lex = &EMPTY_LEXEME

    inline __dealloc__():
        free(this._heads)
        free(this._labels)
        free(this._prev_sib)
        free(this._last_left)
        free(this._last_right)
        free(this._n_left)
        free(this._n_right)
        free(this._sent_starts)

    inline void set_context_tokens(int* ids, int n) noexcept nogil:
        cdef int i, j
        if n == 1:
            if this.B(0) >= 0:
                ids[0] = this.B(0)
            else:
                ids[0] = -1
        elif n == 2:
            ids[0] = this.B(0)
            ids[1] = this.S(0)
        elif n == 3:
            if this.B(0) >= 0:
                ids[0] = this.B(0)
            else:
                ids[0] = -1
            # First word of entity, if any
            if this.entity_is_open():
                ids[1] = this.E(0)
            else:
                ids[1] = -1
            # Last word of entity, if within entity
            if ids[0] == -1 or ids[1] == -1:
                ids[2] = -1
            else:
                ids[2] = ids[0] - 1
        elif n == 8:
            ids[0] = this.B(0)
            ids[1] = this.B(1)
            ids[2] = this.S(0)
            ids[3] = this.S(1)
            ids[4] = this.S(2)
            ids[5] = this.L(this.B(0), 1)
            ids[6] = this.L(this.S(0), 1)
            ids[7] = this.R(this.S(0), 1)
        elif n == 13:
            ids[0] = this.B(0)
            ids[1] = this.B(1)
            ids[2] = this.S(0)
            ids[3] = this.S(1)
            ids[4] = this.S(2)
            ids[5] = this.L(this.S(0), 1)
            ids[6] = this.L(this.S(0), 2)
            ids[6] = this.R(this.S(0), 1)
            ids[7] = this.L(this.B(0), 1)
            ids[8] = this.R(this.S(0), 2)
            ids[9] = this.L(this.S(1), 1)
            ids[10] = this.L(this.S(1), 2)
            ids[11] = this.R(this.S(1), 1)
            ids[12] = this.R(this.S(1), 2)
        elif n == 6:
            for i in range(6):
                ids[i] = -1
            if this.B(0) >= 0:
                ids[0] = this.B(0)
            if this.entity_is_open():
                ent = this.get_ent()
                j = 1
                for i in range(ent.start, this.B(0)):
                    ids[j] = i
                    j += 1
                    if j >= 6:
                        break
        else:
            # TODO error =/
            pass
        for i in range(n):
            if ids[i] >= 0:
                ids[i] += this.offset
            else:
                ids[i] = -1

    inline int S(int i) noexcept nogil const:
        if i >= this._stack.size():
            return -1
        elif i < 0:
            return -1
        return this._stack.at(this._stack.size() - (i+1))

    inline int B(int i) noexcept nogil const:
        if i < 0:
            return -1
        elif i < this._rebuffer.size():
            return this._rebuffer.at(this._rebuffer.size() - (i+1))
        else:
            b_i = this._b_i + (i - this._rebuffer.size())
            if b_i >= this.length:
                return -1
            else:
                return b_i

    inline const TokenC* B_(int i) noexcept nogil const:
        return this.safe_get(this.B(i))

    inline const TokenC* E_(int i) noexcept nogil const:
        return this.safe_get(this.E(i))

    inline const TokenC* safe_get(int i) noexcept nogil const:
        if i < 0 or i >= this.length:
            return &this._empty_token
        else:
            return &this._sent[i]

    inline void get_arcs(vector[ArcC]* out) noexcept nogil const:
        cdef ArcC arc
        for i in range(this.length):
            if this._heads[i] >= 0:
                arc.head = this._heads[i]
                arc.child = i
                arc.label = this._labels[i]
                out.push_back(arc)

    inline int H(int child) noexcept nogil const:
        if child >= this.length or child < 0:
            return -1
        else:
            return this._heads[child]

    inline int E(int i) noexcept nogil const:
        if this._ents.size() == 0:
            return -1
        else:
            return this._ents.back().start

    inline int nth_child(const int* last_child, int head, int idx) noexcept nogil const:
        # The idx-th most recently attached child on one side, from 1.
        if idx < 1 or head < 0 or head >= this.length:
            return -1
        cdef int child = last_child[head]
        cdef int i = 1
        while child != -1 and i < idx:
            child = this._prev_sib[child]
            i += 1
        return child

    inline int L(int head, int idx) noexcept nogil const:
        return this.nth_child(this._last_left, head, idx)

    inline int R(int head, int idx) noexcept nogil const:
        return this.nth_child(this._last_right, head, idx)

    inline bint empty() noexcept nogil const:
        return this._stack.size() == 0

    inline bint eol() noexcept nogil const:
        return this.buffer_length() == 0

    inline bint is_final() noexcept nogil const:
        return this.stack_depth() <= 0 and this.eol()

    inline int cannot_sent_start(int word) noexcept nogil const:
        if word < 0 or word >= this.length:
            return 0
        elif this._sent[word].sent_start == -1:
            return 1
        else:
            return 0

    inline int is_sent_start(int word) noexcept nogil const:
        if word < 0 or word >= this.length:
            return 0
        elif this._sent[word].sent_start == 1:
            return 1
        elif this._sent_starts[word]:
            return 1
        else:
            return 0

    inline void set_sent_start(int word, int value) noexcept nogil:
        if value >= 1 and word >= 0 and word < this.length:
            this._sent_starts[word] = 1

    inline bint has_head(int child) noexcept nogil const:
        return this._heads[child] >= 0

    inline int l_edge(int word) noexcept nogil const:
        return word

    inline int r_edge(int word) noexcept nogil const:
        return word

    inline int n_L(int head) noexcept nogil const:
        if head < 0 or head >= this.length:
            return 0
        return this._n_left[head]

    inline int n_R(int head) noexcept nogil const:
        if head < 0 or head >= this.length:
            return 0
        return this._n_right[head]

    inline bint stack_is_connected() noexcept nogil const:
        return False

    inline bint entity_is_open() noexcept nogil const:
        if this._ents.size() == 0:
            return False
        else:
            return this._ents.back().end == -1

    inline int stack_depth() noexcept nogil const:
        return this._stack.size()

    inline int buffer_length() noexcept nogil const:
        return (this.length - this._b_i) + this._rebuffer.size()

    inline void push() noexcept nogil:
        b0 = this.B(0)
        if this._rebuffer.size():
            b0 = this._rebuffer.back()
            this._rebuffer.pop_back()
        else:
            b0 = this._b_i
            this._b_i += 1
        this._stack.push_back(b0)

    inline void pop() noexcept nogil:
        this._stack.pop_back()

    inline void force_final() noexcept nogil:
        # This should only be used in desperate situations, as it may leave
        # the analysis in an unexpected state.
        this._stack.clear()
        this._b_i = this.length

    inline void unshift() noexcept nogil:
        s0 = this._stack.back()
        this._unshiftable[s0] = 1
        this._rebuffer.push_back(s0)
        this._stack.pop_back()

    inline int is_unshiftable(int item) noexcept nogil const:
        if item >= this._unshiftable.size():
            return 0
        else:
            return this._unshiftable.at(item)

    inline void set_reshiftable(int item) noexcept nogil:
        if item < this._unshiftable.size():
            this._unshiftable[item] = 0

    inline void add_arc(int head, int child, attr_t label) noexcept nogil:
        if head < 0 or head >= this.length or child < 0 or child >= this.length:
            return
        if this.has_head(child):
            this.del_arc(this.H(child), child)
        if head > child:
            this._prev_sib[child] = this._last_left[head]
            this._last_left[head] = child
            this._n_left[head] += 1
        else:
            this._prev_sib[child] = this._last_right[head]
            this._last_right[head] = child
            this._n_right[head] += 1
        this._heads[child] = head
        this._labels[child] = label

    inline void unlink_child(int* last_child, int* n_children, int h_i, int c_i) noexcept nogil:
        # Remove c_i from h_i's list of children, if it's there.
        cdef int child = last_child[h_i]
        if child == c_i:
            last_child[h_i] = this._prev_sib[c_i]
        else:
            while child != -1 and this._prev_sib[child] != c_i:
                child = this._prev_sib[child]
            if child == -1:
                return
            this._prev_sib[child] = this._prev_sib[c_i]
        this._prev_sib[c_i] = -1
        n_children[h_i] -= 1

    inline void del_arc(int h_i, int c_i) noexcept nogil:
        if h_i < 0 or h_i >= this.length or c_i < 0 or c_i >= this.length:
            return
        if this._heads[c_i] != h_i:
            return
        if h_i > c_i:
            this.unlink_child(this._last_left, this._n_left, h_i, c_i)
        else:
            this.unlink_child(this._last_right, this._n_right, h_i, c_i)
        this._heads[c_i] = -1
        this._labels[c_i] = 0

    inline SpanC get_ent() noexcept nogil const:
        cdef SpanC ent
        if this._ents.size() == 0:
            ent.start = 0
            ent.end = 0
            ent.label = 0
            return ent
        else:
            return this._ents.back()

    inline void open_ent(attr_t label) noexcept nogil:
        cdef SpanC ent
        ent.start = this.B(0)
        ent.label = label
        ent.end = -1
        this._ents.push_back(ent)

    inline void close_ent() noexcept nogil:
        this._ents.back().end = this.B(0)+1

    inline void clone(const StateC* src) noexcept nogil:
        this.length = src.length
        this._sent = src._sent
        this._stack = src._stack
        this._rebuffer = src._rebuffer
        this._unshiftable = src._unshiftable
        memcpy(this._heads, src._heads, this.length * sizeof(this._heads[0]))
        memcpy(this._labels, src._labels, this.length * sizeof(this._labels[0]))
        memcpy(this._prev_sib, src._prev_sib, this.length * sizeof(this._prev_sib[0]))
        memcpy(this._last_left, src._last_left, this.length * sizeof(this._last_left[0]))
        memcpy(this._last_right, src._last_right, this.length * sizeof(this._last_right[0]))
        memcpy(this._n_left, src._n_left, this.length * sizeof(this._n_left[0]))
        memcpy(this._n_right, src._n_right, this.length * sizeof(this._n_right[0]))
        memcpy(this._sent_starts, src._sent_starts, this.length * sizeof(this._sent_starts[0]))
        this._ents = src._ents
        this._b_i = src._b_i
        this.offset = src.offset
        this._empty_token = src._empty_token
