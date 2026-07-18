package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.NewsArticle;
import com.divija.ai_shortage_prediction_system.service.NewsArticleService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/news")
@CrossOrigin(origins = "*")
public class NewsArticleController {

    @Autowired
    private NewsArticleService service;

    @PostMapping
    public NewsArticle addNews(@RequestBody NewsArticle news) {
        return service.addNews(news);
    }

    @GetMapping
    public List<NewsArticle> getAllNews() {
        return service.getAllNews();
    }

    @GetMapping("/{id}")
    public Optional<NewsArticle> getNewsById(@PathVariable Long id) {
        return service.getNewsById(id);
    }

    @GetMapping("/state/{state}")
    public List<NewsArticle> getNewsByState(@PathVariable String state) {
        return service.getNewsByState(state);
    }

    @GetMapping("/district/{district}")
    public List<NewsArticle> getNewsByDistrict(@PathVariable String district) {
        return service.getNewsByDistrict(district);
    }

    @GetMapping("/category/{category}")
    public List<NewsArticle> getNewsByCategory(@PathVariable String category) {
        return service.getNewsByCategory(category);
    }

    @PutMapping("/{id}")
    public NewsArticle updateNews(@PathVariable Long id,
                                  @RequestBody NewsArticle news) {
        return service.updateNews(id, news);
    }

    @DeleteMapping("/{id}")
    public String deleteNews(@PathVariable Long id) {
        service.deleteNews(id);
        return "News deleted successfully.";
    }
}