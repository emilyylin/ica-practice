import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Objects;

/** Plain-Java test runner. Usage: java BankingSystemTest [1|2|3|4] */
public class BankingSystemTest {
    static final long DAY = 86_400_000L;
    static int passed = 0, failed = 0;
    static BankingSystem b;

    interface Test { void run() throws Exception; }

    static void check(String name, Test t) {
        try {
            t.run();
            passed++;
            System.out.println("  PASS  " + name);
        } catch (Throwable e) {
            failed++;
            System.out.println("  FAIL  " + name + "  -> " + e);
        }
    }

    static void eq(Object expected, Object actual) {
        if (!Objects.equals(expected, actual))
            throw new AssertionError("expected " + expected + " but got " + actual);
    }

    static List<String> list(String... s) { return new ArrayList<>(Arrays.asList(s)); }

    static void base4() {
        b = new BankingSystem();
        b.createAccount(1, "a");
        b.createAccount(2, "b");
        b.deposit(3, "a", 100);
        b.deposit(4, "b", 50);
    }

    static void level1() {
        System.out.println("Level 1: Accounts");
        check("create", () -> {
            b = new BankingSystem();
            eq(true, b.createAccount(1, "a"));
            eq(false, b.createAccount(2, "a"));
        });
        check("deposit", () -> {
            b = new BankingSystem();
            b.createAccount(1, "a");
            eq(100L, b.deposit(2, "a", 100));
            eq(150L, b.deposit(3, "a", 50));
            eq(null, b.deposit(4, "ghost", 10));
        });
        check("transfer", () -> {
            b = new BankingSystem();
            b.createAccount(1, "a");
            b.createAccount(2, "b");
            b.deposit(3, "a", 100);
            eq(60L, b.transfer(4, "a", "b", 40));
            eq(40L, b.deposit(5, "b", 0));
        });
        check("transfer failures change nothing", () -> {
            b = new BankingSystem();
            b.createAccount(1, "a");
            b.createAccount(2, "b");
            b.deposit(3, "a", 100);
            eq(null, b.transfer(4, "a", "b", 101));
            eq(null, b.transfer(5, "a", "a", 10));
            eq(null, b.transfer(6, "a", "ghost", 10));
            eq(null, b.transfer(7, "ghost", "a", 10));
            eq(100L, b.deposit(8, "a", 0));
            eq(0L, b.deposit(9, "b", 0));
        });
        check("transfer exact balance", () -> {
            b = new BankingSystem();
            b.createAccount(1, "a");
            b.createAccount(2, "b");
            b.deposit(3, "a", 10);
            eq(0L, b.transfer(4, "a", "b", 10));
        });
    }

    static void level2Setup() {
        b = new BankingSystem();
        String[] ids = {"c", "a", "b", "d"};
        for (int i = 0; i < ids.length; i++) {
            b.createAccount(i + 1, ids[i]);
            b.deposit(i + 10, ids[i], 1000);
        }
    }

    static void level2() {
        System.out.println("Level 2: Top spenders");
        check("top spenders order and tie-break", () -> {
            level2Setup();
            b.transfer(20, "a", "b", 100);
            b.transfer(21, "b", "c", 300);
            b.transfer(22, "c", "a", 100);
            eq(list("b(300)", "a(100)", "c(100)"), b.topSpenders(23, 3));
        });
        check("includes zero and n larger than count", () -> {
            level2Setup();
            b.transfer(20, "d", "a", 5);
            eq(list("d(5)", "a(0)", "b(0)", "c(0)"), b.topSpenders(21, 10));
        });
        check("failed transfer not counted", () -> {
            level2Setup();
            b.transfer(20, "a", "b", 5000);
            eq(list("a(0)"), b.topSpenders(21, 1));
        });
        check("incoming and deposit not counted", () -> {
            level2Setup();
            b.transfer(20, "a", "b", 10);
            b.deposit(21, "b", 999);
            eq(list("a(10)", "b(0)"), b.topSpenders(22, 2));
        });
        check("cumulative outgoing", () -> {
            level2Setup();
            b.transfer(20, "b", "a", 10);
            b.transfer(21, "b", "c", 15);
            b.transfer(22, "a", "c", 20);
            eq(list("b(25)", "a(20)"), b.topSpenders(23, 2));
        });
    }

    static void level3Setup() {
        b = new BankingSystem();
        b.createAccount(1, "a");
        b.createAccount(2, "b");
        b.deposit(3, "a", 1000);
    }

    static void level3() {
        System.out.println("Level 3: Payments with cashback");
        check("pay and ids", () -> {
            level3Setup();
            eq("payment1", b.pay(10, "a", 100));
            eq(null, b.pay(11, "a", 10_000));
            eq(null, b.pay(12, "ghost", 1));
            eq("payment2", b.pay(13, "a", 100));
            eq(800L, b.deposit(14, "a", 0));
        });
        check("cashback timing boundary", () -> {
            level3Setup();
            b.pay(10, "a", 250);
            eq(750L, b.deposit(10 + DAY - 1, "a", 0));
            eq("CASHBACK_RECEIVED", b.getPaymentStatus(10 + DAY, "a", "payment1"));
            eq(755L, b.deposit(10 + DAY + 1, "a", 0));
        });
        check("status in progress", () -> {
            level3Setup();
            b.pay(10, "a", 100);
            eq("IN_PROGRESS", b.getPaymentStatus(11, "a", "payment1"));
        });
        check("status failures", () -> {
            level3Setup();
            b.pay(10, "a", 100);
            eq(null, b.getPaymentStatus(11, "b", "payment1"));
            eq(null, b.getPaymentStatus(12, "a", "payment9"));
            eq(null, b.getPaymentStatus(13, "ghost", "payment1"));
        });
        check("cashback rounds down", () -> {
            level3Setup();
            b.pay(10, "a", 49);
            b.pay(11, "a", 151);
            eq(1000L - 49 - 151 + 3, b.deposit(12 + DAY, "a", 0));
        });
        check("pay counts outgoing, cashback does not", () -> {
            level3Setup();
            b.pay(10, "a", 500);
            b.transfer(11, "a", "b", 100);
            eq(list("a(600)", "b(0)"), b.topSpenders(20 + DAY, 2));
        });
        check("cashback before operation enables it", () -> {
            level3Setup();
            b.deposit(4, "b", 100);
            b.pay(10, "b", 100);
            eq(null, b.transfer(11, "b", "a", 1));
            eq(0L, b.transfer(10 + DAY, "b", "a", 2));
        });
        check("many cashbacks in order", () -> {
            level3Setup();
            b.pay(10, "a", 100);
            b.pay(20, "a", 200);
            b.pay(30, "a", 300);
            eq(400L + 2 + 4, b.deposit(25 + DAY, "a", 0));
            eq("IN_PROGRESS", b.getPaymentStatus(26 + DAY, "a", "payment3"));
            eq(412L, b.deposit(40 + DAY, "a", 0));
        });
    }

    static void level4() {
        System.out.println("Level 4: Merges and historical balances");
        check("merge basic", () -> {
            base4();
            eq(true, b.mergeAccounts(5, "a", "b"));
            eq(150L, b.deposit(6, "a", 0));
            eq(null, b.deposit(7, "b", 1));
            eq(false, b.mergeAccounts(8, "a", "b"));
        });
        check("merge failures", () -> {
            base4();
            eq(false, b.mergeAccounts(5, "a", "a"));
            eq(false, b.mergeAccounts(6, "a", "ghost"));
            eq(false, b.mergeAccounts(7, "ghost", "a"));
            eq(100L, b.deposit(8, "a", 0));
        });
        check("merge combines outgoing", () -> {
            base4();
            b.createAccount(5, "c");
            b.transfer(6, "a", "c", 30);
            b.transfer(7, "b", "c", 20);
            b.mergeAccounts(8, "a", "b");
            eq(list("a(50)", "c(0)"), b.topSpenders(9, 5));
        });
        check("merge moves payments and cashback", () -> {
            base4();
            b.pay(10, "b", 50);
            b.mergeAccounts(11, "a", "b");
            eq("IN_PROGRESS", b.getPaymentStatus(12, "a", "payment1"));
            eq(null, b.getPaymentStatus(13, "b", "payment1"));
            eq(101L, b.deposit(10 + DAY, "a", 0));
            eq("CASHBACK_RECEIVED", b.getPaymentStatus(20 + DAY, "a", "payment1"));
        });
        check("recreate after merge", () -> {
            base4();
            b.pay(10, "b", 50);
            b.mergeAccounts(11, "a", "b");
            eq(true, b.createAccount(12, "b"));
            eq(0L, b.deposit(13, "b", 0));
            eq(null, b.getPaymentStatus(14, "b", "payment1"));
            eq(list("a(50)", "b(0)"), b.topSpenders(15, 5));
        });
        check("get balance history", () -> {
            base4();
            b.transfer(10, "a", "b", 30);
            b.deposit(20, "a", 5);
            eq(null, b.getBalance(21, "a", 0));
            eq(0L, b.getBalance(22, "a", 1));
            eq(100L, b.getBalance(23, "a", 3));
            eq(100L, b.getBalance(24, "a", 9));
            eq(70L, b.getBalance(25, "a", 10));
            eq(80L, b.getBalance(26, "b", 15));
            eq(75L, b.getBalance(27, "a", 27));
            eq(null, b.getBalance(28, "ghost", 5));
        });
        check("get balance merge", () -> {
            base4();
            b.mergeAccounts(10, "a", "b");
            eq(50L, b.getBalance(11, "b", 9));
            eq(null, b.getBalance(12, "b", 10));
            eq(100L, b.getBalance(13, "a", 9));
            eq(150L, b.getBalance(14, "a", 10));
        });
        check("get balance cashback at due time", () -> {
            base4();
            b.pay(10, "a", 100);
            eq(0L, b.getBalance(5 * DAY, "a", 10 + DAY - 1));
            eq(2L, b.getBalance(5 * DAY + 1, "a", 10 + DAY));
        });
        check("get balance recreated account lives", () -> {
            base4();
            b.mergeAccounts(10, "a", "b");
            b.createAccount(20, "b");
            b.deposit(30, "b", 7);
            eq(50L, b.getBalance(31, "b", 5));
            eq(null, b.getBalance(32, "b", 15));
            eq(0L, b.getBalance(33, "b", 25));
            eq(7L, b.getBalance(34, "b", 30));
        });
        check("merged cashback goes to target in history", () -> {
            base4();
            b.pay(10, "b", 50);
            b.mergeAccounts(20, "a", "b");
            eq(101L, b.getBalance(2 * DAY, "a", 10 + DAY));
            eq(null, b.getBalance(2 * DAY + 1, "b", 10 + DAY));
        });
    }

    public static void main(String[] args) {
        int only = args.length > 0 ? Integer.parseInt(args[0]) : 0;
        if (only == 0 || only == 1) level1();
        if (only == 0 || only == 2) level2();
        if (only == 0 || only == 3) level3();
        if (only == 0 || only == 4) level4();
        System.out.println();
        System.out.println("Passed: " + passed + "   Failed: " + failed + "   Total: " + (passed + failed));
        System.exit(failed == 0 ? 0 : 1);
    }
}
