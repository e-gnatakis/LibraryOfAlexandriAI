import java.io.File;
import eu.solven.matmul.verifiers.SymbolicVerifier;

/** Runs the Matrix Multiplication Catalog's own exact symbolic verifier. */
public final class VerifyAlphaTensorWithCatalog {
    private VerifyAlphaTensorWithCatalog() {}

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            throw new IllegalArgumentException("usage: VerifyAlphaTensorWithCatalog <scheme.json>");
        }
        SymbolicVerifier.Result result = SymbolicVerifier.verify(new File(args[0]));
        System.out.println(result);
        if (!result.verified() || result.algebra() != SymbolicVerifier.Algebra.F2) {
            System.err.println("Expected an exact F2 verification, got: " + result);
            System.exit(1);
        }
    }
}
