import java.util.ArrayList;
import java.util.List;

/** Implement the Banking System here. Spec: README.md. Tests: BankingSystemTest. */
public class BankingSystem {

    public BankingSystem() {
    }

    // ── Level 1 ──────────────────────────────────────────────────
    /** New account with balance 0. Returns false if it already exists. */
    public boolean createAccount(long timestamp, String accountId) {
        return false;
    }

    /** Returns the new balance, or null if the account doesn't exist. */
    public Long deposit(long timestamp, String accountId, long amount) {
        return null;
    }

    /** Moves amount from source to target; returns the source's new balance, or null on failure. */
    public Long transfer(long timestamp, String sourceId, String targetId, long amount) {
        return null;
    }

    // ── Level 2 ──────────────────────────────────────────────────
    /** Up to n entries "accountId(totalOutgoing)", outgoing desc, then id asc. */
    public List<String> topSpenders(long timestamp, int n) {
        return new ArrayList<>();
    }

    // ── Level 3 ──────────────────────────────────────────────────
    /** Withdraws amount; returns "paymentK" on success, null on failure. 2% cashback after 24h. */
    public String pay(long timestamp, String accountId, long amount) {
        return null;
    }

    /** "IN_PROGRESS" or "CASHBACK_RECEIVED", or null if invalid / not owned by accountId. */
    public String getPaymentStatus(long timestamp, String accountId, String payment) {
        return null;
    }

    // ── Level 4 ──────────────────────────────────────────────────
    /** Merges accountId2 into accountId1; accountId2 stops existing. */
    public boolean mergeAccounts(long timestamp, String accountId1, String accountId2) {
        return false;
    }

    /** Balance of accountId at timeAt, or null if no such account existed then. */
    public Long getBalance(long timestamp, String accountId, long timeAt) {
        return null;
    }
}
