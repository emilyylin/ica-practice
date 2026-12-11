import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/** Reference solution. */
public class BankingSystem {

    static final long DAY = 86_400_000L;

    static class Event {           // balance after a change, at time t
        long t; long balance;
        Event(long t, long balance) { this.t = t; this.balance = balance; }
    }

    static class Account {
        String id; long balance; long outgoing;
        long created; Long closed;           // closed = merge time, null if alive
        List<Event> history = new ArrayList<>();
        Account(String id, long created) { this.id = id; this.created = created; record(created); }
        void record(long t) { history.add(new Event(t, balance)); }
    }

    static class Payment {
        String id; Account owner; long amount; long cashbackAt; int seq;
    }

    private final Map<String, Account> live = new HashMap<>();
    private final Map<String, List<Account>> lives = new HashMap<>();   // all incarnations, incl. merged
    private final Map<String, Payment> payments = new HashMap<>();
    private final PriorityQueue<Payment> pending = new PriorityQueue<>(
            Comparator.comparingLong((Payment p) -> p.cashbackAt).thenComparingInt(p -> p.seq));
    private int paymentCounter = 0;

    public BankingSystem() {
    }

    /** Apply every cashback due at or before t, in due-time then creation order. */
    private void process(long t) {
        while (!pending.isEmpty() && pending.peek().cashbackAt <= t) {
            Payment p = pending.poll();
            p.owner.balance += p.amount * 2 / 100;
            p.owner.record(p.cashbackAt);     // history uses the due time, not t
        }
    }

    private void addLife(Account a) {
        live.put(a.id, a);
        lives.computeIfAbsent(a.id, k -> new ArrayList<>()).add(a);
    }

    // ── Level 1 ──────────────────────────────────────────────────
    public boolean createAccount(long timestamp, String accountId) {
        process(timestamp);
        if (live.containsKey(accountId)) return false;
        addLife(new Account(accountId, timestamp));
        return true;
    }

    public Long deposit(long timestamp, String accountId, long amount) {
        process(timestamp);
        Account a = live.get(accountId);
        if (a == null) return null;
        a.balance += amount;
        a.record(timestamp);
        return a.balance;
    }

    public Long transfer(long timestamp, String sourceId, String targetId, long amount) {
        process(timestamp);
        Account s = live.get(sourceId), d = live.get(targetId);
        if (s == null || d == null || sourceId.equals(targetId) || s.balance < amount) return null;
        s.balance -= amount;
        s.outgoing += amount;
        d.balance += amount;
        s.record(timestamp);
        d.record(timestamp);
        return s.balance;
    }

    // ── Level 2 ──────────────────────────────────────────────────
    public List<String> topSpenders(long timestamp, int n) {
        process(timestamp);
        List<Account> all = new ArrayList<>(live.values());
        all.sort(Comparator.comparingLong((Account a) -> -a.outgoing).thenComparing(a -> a.id));
        List<String> out = new ArrayList<>();
        for (int i = 0; i < Math.min(n, all.size()); i++)
            out.add(all.get(i).id + "(" + all.get(i).outgoing + ")");
        return out;
    }

    // ── Level 3 ──────────────────────────────────────────────────
    public String pay(long timestamp, String accountId, long amount) {
        process(timestamp);
        Account a = live.get(accountId);
        if (a == null || a.balance < amount) return null;
        a.balance -= amount;
        a.outgoing += amount;
        a.record(timestamp);
        Payment p = new Payment();
        p.id = "payment" + (++paymentCounter);
        p.owner = a; p.amount = amount; p.cashbackAt = timestamp + DAY; p.seq = paymentCounter;
        payments.put(p.id, p);
        pending.add(p);
        return p.id;
    }

    public String getPaymentStatus(long timestamp, String accountId, String payment) {
        process(timestamp);
        Account a = live.get(accountId);
        Payment p = payments.get(payment);
        if (a == null || p == null || p.owner != a) return null;
        return timestamp >= p.cashbackAt ? "CASHBACK_RECEIVED" : "IN_PROGRESS";
    }

    // ── Level 4 ──────────────────────────────────────────────────
    public boolean mergeAccounts(long timestamp, String id1, String id2) {
        process(timestamp);
        Account a = live.get(id1), b = live.get(id2);
        if (id1.equals(id2) || a == null || b == null) return false;
        a.balance += b.balance;
        a.outgoing += b.outgoing;
        a.record(timestamp);
        for (Payment p : payments.values()) if (p.owner == b) p.owner = a;
        b.closed = timestamp;
        live.remove(id2);
        return true;
    }

    public Long getBalance(long timestamp, String accountId, long timeAt) {
        process(timestamp);
        List<Account> ls = lives.get(accountId);
        if (ls == null) return null;
        for (Account a : ls) {
            boolean existed = a.created <= timeAt && (a.closed == null || timeAt < a.closed);
            if (!existed) continue;
            long bal = 0;
            for (Event e : a.history) {
                if (e.t <= timeAt) bal = e.balance; else break;
            }
            return bal;
        }
        return null;
    }
}
