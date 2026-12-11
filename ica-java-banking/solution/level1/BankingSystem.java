import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Level 1 solution: accounts, deposits, and transfers. */
public class BankingSystem {

    static class Account {
        String id;
        long balance = 0;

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
        d.balance += amount;
        return s.balance;
    }

    // ── Later levels (stubs) ─────────────────────────────────────
    public List<String> topSpenders(long timestamp, int n) { return List.of(); }
    public String pay(long timestamp, String accountId, long amount) { return null; }
    public String getPaymentStatus(long timestamp, String accountId, String payment) { return null; }
    public boolean mergeAccounts(long timestamp, String id1, String id2) { return false; }
    public Long getBalance(long timestamp, String accountId, long timeAt) { return null; }
}
