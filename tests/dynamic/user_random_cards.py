import random


class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __eq__(self, other):
        return isinstance(other, Card) and self.rank == other.rank and self.suit == other.suit

    def __hash__(self):
        return hash((self.rank, self.suit))

    def __lt__(self, other):
        return (self.rank, self.suit) < (other.rank, other.suit)

    def __repr__(self):
        return f"Card({self.rank}, {self.suit!r})"


class Deck:
    def __init__(self):
        self.cards = [Card(r, s) for s in "CDHS" for r in range(1, 6)]

    def deal(self, n):
        return random.sample(self.cards, n)


random.seed(2024)
d = Deck()
random.shuffle(d.cards)
print(d.cards[:5])
hand = d.deal(4)
print(sorted(hand))
print(max(hand), min(hand))
print(random.choice(d.cards))
print(random.choices(d.cards, k=3))
print(random.choices(d.cards, weights=[c.rank for c in d.cards], k=4))
print(len(set(hand)), hand[0] == hand[0], hand[0] == hand[1])
print(Card(2, "H") in d.cards, d.cards.index(Card(3, "S")) >= 0)
