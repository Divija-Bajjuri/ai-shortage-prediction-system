package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.State;
import com.divija.ai_shortage_prediction_system.service.StateService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/states")
@CrossOrigin(origins = "*")
public class StateController {

    @Autowired
    private StateService stateService;

    @PostMapping
    public State addState(@RequestBody State state) {
        return stateService.addState(state);
    }

    @GetMapping
    public List<State> getAllStates() {
        return stateService.getAllStates();
    }

    @GetMapping("/{id}")
    public Optional<State> getStateById(@PathVariable Long id) {
        return stateService.getStateById(id);
    }

    @PutMapping("/{id}")
    public State updateState(@PathVariable Long id, @RequestBody State state) {
        return stateService.updateState(id, state);
    }

    @DeleteMapping("/{id}")
    public String deleteState(@PathVariable Long id) {
        stateService.deleteState(id);
        return "State deleted successfully.";
    }
}
