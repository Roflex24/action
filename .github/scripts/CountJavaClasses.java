import com.sun.source.tree.ClassTree;
import com.sun.source.tree.Tree;
import com.sun.source.util.JavacTask;
import com.sun.source.util.TreeScanner;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.ToolProvider;

class CountJavaClasses {
    public static void main(String[] args) throws Exception {
        var trackedFiles = new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
        if (trackedFiles.isEmpty()) {
            System.out.println(0);
            return;
        }

        var paths = Arrays.stream(trackedFiles.split("\0")).map(Path::of).toList();
        var compiler = ToolProvider.getSystemJavaCompiler();
        var diagnostics = new DiagnosticCollector<JavaFileObject>();
        try (var files = compiler.getStandardFileManager(diagnostics, Locale.ROOT, StandardCharsets.UTF_8)) {
            var task = (JavacTask) compiler.getTask(
                    null, files, diagnostics, List.of("-proc:none"), null, files.getJavaFileObjectsFromPaths(paths));
            var counter = new ClassCounter();
            for (var unit : task.parse()) {
                counter.scan(unit, null);
            }
            for (var diagnostic : diagnostics.getDiagnostics()) {
                if (diagnostic.getKind() == Diagnostic.Kind.ERROR) {
                    throw new IllegalStateException("Cannot parse Java sources: " + diagnostic);
                }
            }
            System.out.println(counter.count);
        }
    }

    private static class ClassCounter extends TreeScanner<Void, Void> {
        private int count;

        @Override
        public Void visitClass(ClassTree tree, Void unused) {
            if (tree.getKind() == Tree.Kind.CLASS && tree.getSimpleName().length() > 0) {
                count++;
            }
            return super.visitClass(tree, unused);
        }
    }
}
