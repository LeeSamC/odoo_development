import {Component, useState, onWillStart} from "@odoo/owl"

import {registry} from "@web/core/registry"

import {useService} from "@web/core/utils/hooks"

class LibraryDashboard extends Component {
    static template = "library_management.LibraryDashboard";

    setup() {
        this.orm = useService("orm")

        this.state = useState({
            totalBooks: 0,
            availableBooks: 0,
            activeLoans: 0,
            totalLoans: 0
        });

        onWillStart(async () => {
            await this.loadData();
        });
    }

    async loadData() {
        const [
            totalBooks,
            availableBooks,
            activeLoans,
            totalLoans
        ] = await Promise.all([

            this.orm.searchCount(
                "library.book",
                []
            ),

            this.orm.searchCount(
                "library.book",
                [["available", "=", true]]
            ),

            this.orm.searchCount(
                "library.loan",
                [["state", "=", "borrowed"]]
            ),
            
            this.orm.searchCount(
                "library.loan",
                []
            )
        ]);

        this.state.totalBooks = totalBooks;

        this.state.availableBooks = availableBooks;

        this.state.activeLoans = activeLoans;

        this.state.totalLoans = totalLoans;
    }
}

registry.category("actions").add(
    "library_dashboard",
    LibraryDashboard
)