package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.NewsArticle;
import com.divija.ai_shortage_prediction_system.repository.NewsArticleRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class NewsArticleService {

    @Autowired
    private NewsArticleRepository repository;

    public NewsArticle addNews(NewsArticle news) {
        return repository.save(news);
    }

    public List<NewsArticle> getAllNews() {
        return repository.findAll();
    }

    public Optional<NewsArticle> getNewsById(Long id) {
        return repository.findById(id);
    }

    public List<NewsArticle> getNewsByState(String state) {
        return repository.findByAffectedState(state);
    }

    public List<NewsArticle> getNewsByDistrict(String district) {
        return repository.findByAffectedDistrict(district);
    }

    public List<NewsArticle> getNewsByCategory(String category) {
        return repository.findByCategory(category);
    }

    public NewsArticle updateNews(Long id, NewsArticle updatedNews) {

        Optional<NewsArticle> existing = repository.findById(id);

        if (existing.isPresent()) {

            NewsArticle news = existing.get();

            news.setTitle(updatedNews.getTitle());
            news.setDescription(updatedNews.getDescription());
            news.setSource(updatedNews.getSource());
            news.setCategory(updatedNews.getCategory());
            news.setAffectedState(updatedNews.getAffectedState());
            news.setAffectedDistrict(updatedNews.getAffectedDistrict());
            news.setPublishedDate(updatedNews.getPublishedDate());
            news.setNewsUrl(updatedNews.getNewsUrl());

            return repository.save(news);
        }

        return null;
    }

    public void deleteNews(Long id) {
        repository.deleteById(id);
    }
}