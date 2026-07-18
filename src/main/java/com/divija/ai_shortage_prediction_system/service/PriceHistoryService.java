package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.PriceHistory;
import com.divija.ai_shortage_prediction_system.repository.PriceHistoryRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@Service
public class PriceHistoryService {

    @Autowired
    private PriceHistoryRepository repository;

    public PriceHistory addPriceHistory(PriceHistory priceHistory) {
        return repository.save(priceHistory);
    }

    public List<PriceHistory> getAllPriceHistory() {
        return repository.findAll();
    }

    public Optional<PriceHistory> getPriceHistoryById(Long id) {
        return repository.findById(id);
    }

    public List<PriceHistory> getPriceHistoryByCommodity(Long commodityId) {
        return repository.findByCommodityId(commodityId);
    }

    public List<PriceHistory> getPriceHistoryByState(Long stateId) {
        return repository.findByStateId(stateId);
    }

    public List<PriceHistory> getPriceHistoryByDistrict(Long districtId) {
        return repository.findByDistrictId(districtId);
    }

    public List<PriceHistory> getPriceHistoryByDate(LocalDate date) {
        return repository.findByRecordedDate(date);
    }

    public List<PriceHistory> getPriceHistoryByCommodityAndState(Long commodityId, Long stateId) {
        return repository.findByCommodityIdAndStateId(commodityId, stateId);
    }

    public PriceHistory updatePriceHistory(Long id, PriceHistory updatedPriceHistory) {

        Optional<PriceHistory> existing = repository.findById(id);

        if (existing.isPresent()) {

            PriceHistory history = existing.get();

            history.setCommodity(updatedPriceHistory.getCommodity());
            history.setState(updatedPriceHistory.getState());
            history.setDistrict(updatedPriceHistory.getDistrict());
            history.setPrice(updatedPriceHistory.getPrice());
            history.setUnit(updatedPriceHistory.getUnit());
            history.setRecordedDate(updatedPriceHistory.getRecordedDate());

            return repository.save(history);
        }

        return null;
    }

    public void deletePriceHistory(Long id) {
        repository.deleteById(id);
    }
}