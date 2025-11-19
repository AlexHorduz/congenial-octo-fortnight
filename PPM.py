from math import log

class Model:
    def __init__(self, order, alph_size):
        self.cnt = 0
        self.alph_size = alph_size
        self.order = order
        self.orders = [Order(i) for i in range(order + 1)]

    def printModel(self):
        s = f"Total characters read: {self.cnt}\n"
        for i in range(self.order + 1):
            self.printOrder(i)

    def printOrder(self, n):
        o = self.orders[n]
        s = f"Order {n}: ({o.cnt})\n"
        for cont in o.contexts:
            if n > 0:
                s += f"  '{cont}': ({o.contexts[cont].cnt})\n"
            for char in o.contexts[cont].chars:
                s += f"     '{char}': {o.contexts[cont].chars[char]}\n"
        s += "\n"
        print(s)

    def update(self, c, cont):
        if len(cont) > self.order:
            raise ValueError("Context is longer than model order!")
        order = self.orders[len(cont)]
        if not order.hasContext(cont):
            order.addContext(cont)
        context = order.contexts[cont]
        if not context.hasChar(c):
            context.addChar(c)
        context.incCharCount(c)
        order.cnt += 1
        if order.n > 0:
            self.update(c, cont[1:])
        else:
            self.cnt += 1

    def read(self, s):
        if len(s) == 0:
            return
        for i in range(len(s)):
            cont = s[max(0, i - self.order):i]
            self.update(s[i], cont)

    def p(self, c, cont):
        if len(cont) > self.order:
            raise ValueError("Context is longer than order!")
        order = self.orders[len(cont)]
        if not order.hasContext(cont):
            return 1.0 / self.alph_size if order.n == 0 else self.p(c, cont[1:])
        context = order.contexts[cont]
        if not context.hasChar(c):
            return 1.0 / self.alph_size if order.n == 0 else self.p(c, cont[1:])
        return float(context.getCharCount(c)) / context.cnt

    def merge(self, m):
        if self.order != m.order or self.alph_size != m.alph_size:
            raise ValueError("Models must have the same order and alphabet size to merge")
        self.cnt += m.cnt
        for i in range(self.order + 1):
            self.orders[i].merge(m.orders[i])

    def negate(self, m):
        if self.order != m.order or self.alph_size != m.alph_size or self.cnt < m.cnt:
            raise ValueError("Model to negate is not valid")
        self.cnt -= m.cnt
        for i in range(self.order + 1):
            self.orders[i].negate(m.orders[i])


class Order:
    def __init__(self, n):
        self.n = n
        self.cnt = 0
        self.contexts = {}

    def hasContext(self, context):
        return context in self.contexts

    def addContext(self, context):
        self.contexts[context] = Context()

    def merge(self, o):
        self.cnt += o.cnt
        for c in o.contexts:
            if not self.hasContext(c):
                self.contexts[c] = o.contexts[c]
            else:
                self.contexts[c].merge(o.contexts[c])

    def negate(self, o):
        if self.cnt < o.cnt:
            raise ValueError("Cannot negate models")
        self.cnt -= o.cnt
        for c in o.contexts:
            if not self.hasContext(c):
                raise ValueError("Cannot negate models")
            self.contexts[c].negate(o.contexts[c])
        empty = [c for c in self.contexts if len(self.contexts[c].chars) == 0]
        for c in empty:
            del self.contexts[c]


class Context:
    def __init__(self):
        self.chars = {}
        self.cnt = 0

    def hasChar(self, c):
        return c in self.chars

    def addChar(self, c):
        self.chars[c] = 0

    def incCharCount(self, c):
        self.cnt += 1
        self.chars[c] += 1

    def getCharCount(self, c):
        return self.chars[c]

    def merge(self, cont):
        self.cnt += cont.cnt
        for c in cont.chars:
            if not self.hasChar(c):
                self.chars[c] = cont.chars[c]
            else:
                self.chars[c] += cont.chars[c]

    def negate(self, cont):
        if self.cnt < cont.cnt:
            raise ValueError("Cannot negate contexts")
        self.cnt -= cont.cnt
        for c in cont.chars:
            if (not self.hasChar(c)) or (self.chars[c] < cont.chars[c]):
                raise ValueError("Cannot negate contexts")
            self.chars[c] -= cont.chars[c]
        empty = [c for c in self.chars if self.chars[c] == 0]
        for c in empty:
            del self.chars[c]


# Cross-entropy function
def h(model, s):
    n = len(s)
    _h = 0
    for i in range(n):
        context = s[max(0, i - model.order):i]
        _h -= log(model.p(s[i], context), 2)
    return _h / n