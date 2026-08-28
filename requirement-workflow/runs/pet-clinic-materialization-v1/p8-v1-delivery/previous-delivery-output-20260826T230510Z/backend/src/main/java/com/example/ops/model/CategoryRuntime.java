package com.example.ops.model;

import org.springframework.data.domain.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Service
class CategoryService {
    private final CategoryRepo categories;
    private final ResourceRepo resources;
    CategoryService(CategoryRepo categories, ResourceRepo resources) { this.categories = categories; this.resources = resources; }
    Page<Category> list(Pageable pageable) { return categories.findAll(pageable); }
    List<Category> active() { return categories.findByStatusOrderBySortOrderAscNameAsc(Enums.CategoryStatus.ACTIVE); }
    @Transactional Category save(Long id, CategoryRequest req) {
        if (req.name() == null || req.name().isBlank()) throw new IllegalArgumentException("Category name is required");
        Category c = id == null ? new Category() : categories.findById(id).orElseThrow();
        c.name = req.name().trim();
        c.description = req.description();
        c.status = Optional.ofNullable(req.status()).orElse(Enums.CategoryStatus.ACTIVE);
        c.sortOrder = Optional.ofNullable(req.sortOrder()).orElse(0);
        c.parentCategory = req.parentCategoryId() == null ? null : categories.findById(req.parentCategoryId()).orElseThrow();
        if (c.parentCategory != null && Objects.equals(c.parentCategory.id, c.id)) throw new IllegalArgumentException("Category cannot be its own parent");
        return categories.save(c);
    }
    @Transactional void delete(Long id) {
        Category c = categories.findById(id).orElseThrow();
        // Keep delete safe: catalog items retain their denormalized category label.
        resources.findAll().forEach(r -> {
            if (r.categoryRef != null && Objects.equals(r.categoryRef.id, id)) {
                r.categoryRef = null;
                resources.save(r);
            }
        });
        categories.delete(c);
    }
}
