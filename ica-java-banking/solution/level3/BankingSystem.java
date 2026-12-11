import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/** Level 3 solution: adds pay, delayed 2% cashback (24h), and getPaymentStatus. */
public class BankingSystem {

    static final long DAY = 86_400_000L;

    static class Account {
        String id;
        long balance = 0;
        long outgoing = 0;

        Account(String id) {
            this.id = id;
        }
    }

    static class Payment {
        String id;
        Account owner;
        long amount;
        long cashbackAt;
        int seq;
    }

    private final Map<String, Account> live = new HashMap<>();
    private final Map<String, Payment> payments = new HashMap<>();
    private final PriorityQueue<Payment> pending = new PriorityQueue<>(
            Comparator.comparingLong((Payment p) -> p.cashbackAt).thenComparingInt(p -> p.seq));
    private int paymentCounter = 0;

    public BankingSystem() {
    }

    private void process(long t) {
        while (!pending.isEmpty() && pending.peek().cashbackAt <= t) {
            Payment p = pending.poll();
            p.owner.balance += p.amount * 2 / 100;
        }
    }

    // ── Level 1 ──────────────────────────────────────────────────
    public boolean createAccount(long timestamp, String accountId) {
        process(timestamp);
        if (live.containsKey(accountId)) return false;
        live.put(accountId, new Account(accountId));
        return true;
    }

    public Long deposit(long timestamp, String accountId, long amount) {
        process(timestamp);
        Account a = live.get(accountId);
        if (a == null) return null;
        a.balance += amount;
        return a.balance;
    }

    public Long transfer(long timestamp, String sourceId, String targetId, long amount) {
        process(timestamp);
        Account s = live.get(sourceId), d = live.get(targetId);
        if (s == null || d == null || sourceId.equals(targetId) || s.balance < amount) return null;
        s.balance -= amount;
        s.outgoing += amount;
        d.balance += amount;
        return s.balance;
    }

    // ── Level 2 ──────────────────────────────────────────────────
    public List<String> topSpenders(long timestamp, int n) {
        process(timestamp);
        List<Account> all = new ArrayList<>(live.values());
        all.sort(Comparator.comparingLong((Account a) -> -a.outgoing).thenComparing(a -> a.id));
        List<String> out = new ArrayList<>();
        for (int i = 0; i < Math.min(n, all.size()); i++) {
            out.add(all.get(i).id + "(" + all.get(i).outgoing + ")");
        }
        return out;
    }

    // ── Level 3 ──────────────────────────────────────────────────
    public String pay(long timestamp, String accountId, long amount) {
        process(timestamp);
        Account a = live.get(accountId);
        if (a == null || a.balance < amount) return null;
        a.balance -= amount;
        a.outgoing += amount;
        Payment p = new Payment();
        p.id = "payment" + (++paymentCounter);
        p.owner = a;
        p.amount = amount;
        p.cashbackAt = timestamp + DAY;
        p.seq = paymentCounter;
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

    // ── Later levels (stubs) ─────────────────────────────────────
    public boolean mergeAccounts(long timestamp, String id1, String id2) { return false; }
    public Long getBalance(long timestamp, String accountId, long timeAt) { return null; }
}
