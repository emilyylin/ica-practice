import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Level 2 solution: adds outgoing tracking and topSpenders. */
public class BankingSystem {

    static class Account {
        String id;
        long balance = 0;
        long outgoing = 0;

        Account(String id) {
            this.id = id;
        }
    }

    private final Map<String, Account> live = new HashMap<>();

    public BankingSystem() {
    }

    // ── Level 1 ──────────────────────────────────────────────────
    public boolean createAccount(long timestamp, String accountId) {
        if (live.containsKey(accountId)) return false;
        live.put(accountId, new Account(accountId));
        return true;
    }

    public Long deposit(long timestamp, String accountId, long amount) {
        Account a = live.get(accountId);
        if (a == null) return null;
        a.balance += amount;
        return a.balance;
    }

    public Long transfer(long timestamp, String sourceId, String targetId, long amount) {
        Account s = live.get(sourceId), d = live.get(targetId);
        if (s == null || d == null || sourceId.equals(targetId) || s.balance < amount) return null;
        s.balance -= amount;
        s.outgoing += amount;
        d.balance += amount;
        return s.balance;
    }

    // ── Level 2 ──────────────────────────────────────────────────
    public List<String> topSpenders(long timestamp, int n) {
        List<Account> all = new ArrayList<>(live.values());
        all.sort(Comparator.comparingLong((Account a) -> -a.outgoing).thenComparing(a -> a.id));
        List<String> out = new ArrayList<>();
        for (int i = 0; i < Math.min(n, all.size()); i++) {
            out.add(all.get(i).id + "(" + all.get(i).outgoing + ")");
        }
        return out;
    }

    // ── Later levels (stubs) ─────────────────────────────────────
    public String pay(long timestamp, String accountId, long amount) { return null; }
    public String getPaymentStatus(long timestamp, String accountId, String payment) { return null; }
    public boolean mergeAccounts(long timestamp, String id1, String id2) { return false; }
    public Long getBalance(long timestamp, String accountId, long timeAt) { return null; }
}
