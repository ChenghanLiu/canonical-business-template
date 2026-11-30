package com.example.ops;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.SmartInitializingSingleton;
import org.springframework.stereotype.Component;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.*;
import java.util.*;

/** Private owned-runtime snapshot. No HTTP endpoint or authentication bypass. */
@Component
public class EndpointInventory implements SmartInitializingSingleton {
    private final RequestMappingHandlerMapping mappings;
    private final ObjectMapper json;
    private final String output;
    public EndpointInventory(@Qualifier("requestMappingHandlerMapping") RequestMappingHandlerMapping mappings,
                             ObjectMapper json, @Value("${factory.endpoint-inventory:}") String output) {
        this.mappings = mappings; this.json = json; this.output = output;
    }
    public List<Map<String, String>> rows() {
        var rows = new TreeMap<String, Map<String, String>>();
        mappings.getHandlerMethods().keySet().forEach(mapping -> {
            var methods = mapping.getMethodsCondition().getMethods();
            if (methods.isEmpty()) methods = EnumSet.allOf(RequestMethod.class);
            for (var method : methods) for (var path : mapping.getPatternValues()) {
                rows.put(method.name() + " " + path, Map.of("method", method.name(), "path", path));
            }
        });
        return new ArrayList<>(rows.values());
    }
    public void export(Path path) throws IOException {
        Path pending = path.resolveSibling(path.getFileName() + ".pending");
        Files.writeString(pending, json.writeValueAsString(rows()));
        Files.move(pending, path, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
    }
    @Override
    public void afterSingletonsInstantiated() {
        if (!output.isBlank()) {
            try { export(Path.of(output)); }
            catch (IOException error) { throw new UncheckedIOException(error); }
        }
    }
}
